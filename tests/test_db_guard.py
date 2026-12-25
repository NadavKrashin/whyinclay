"""scripts/db_guard.sh against real, throwaway Postgres servers (own folder, own port, never 5432)."""
import os
import shutil
import socket
import subprocess
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
GUARD = ROOT / "scripts" / "db_guard.sh"
BIN = next((p for p in [Path("/opt/homebrew/opt/postgresql@16/bin"), *sorted(Path("/usr/lib/postgresql").glob("*/bin"))]
            if (p / "initdb").exists()), None)
pytestmark = pytest.mark.skipif(BIN is None or not shutil.which("lsof", path="/usr/sbin:/usr/bin") or os.geteuid() == 0,
                                reason="needs Postgres binaries, lsof and a non-root user")
ENV = {**os.environ, "LC_ALL": "en_US.UTF-8" if os.uname().sysname == "Darwin" else "C.UTF-8"}


@pytest.fixture(autouse=True)
def clean_db():
    """These tests don't use the app's test database."""


@pytest.fixture(scope="module")
def template(tmp_path_factory):
    d = tmp_path_factory.mktemp("pg") / "data"
    subprocess.run([BIN / "initdb", "-D", d, "-U", "postgres", "-A", "trust"], env=ENV, check=True, capture_output=True)
    return d


class Pg:
    def __init__(self, template, tmp):
        self.tmp, self.data, self.state, self.sent = tmp, tmp / "data", tmp / "state" / "db_down", tmp / "sent.txt"
        shutil.copytree(template, self.data)
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        self.lock, self.proc = self.data / "postmaster.pid", None
        self.notify = tmp / "notify.sh"
        self.notify.write_text(f'#!/bin/bash\n[ -e "{tmp}/offline" ] && exit 1\necho "$1 | $2" | tr "\\n" " " >> "{self.sent}"\necho >> "{self.sent}"\n')
        self.notify.chmod(0o755)

    def start(self):
        """Like launchd's KeepAlive: keep trying to start Postgres until it stays up."""
        self.proc = subprocess.Popen(
            ["/bin/bash", "-c", 'trap "kill \\$! 2>/dev/null; wait; exit" TERM; while :; do "$0" -D "$1" -p "$2" -k "" '
             '-c listen_addresses=127.0.0.1 & wait $!; sleep 0.3; done', str(BIN / "postgres"), str(self.data), str(self.port)],
            env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def up(self, wait=10.0):
        end = time.time() + wait
        while time.time() < end:
            if subprocess.run([BIN / "pg_isready", "-q", "-h", "127.0.0.1", "-p", str(self.port)]).returncode == 0:
                return True
            time.sleep(0.1)
        return False

    def stop(self):
        if self.proc:
            self.proc.terminate()
            self.proc.wait(15)

    def write_lock(self, pid, started):
        self.lock.write_text(f"{pid}\n{self.data}\n{started}\n{self.port}\n\n127.0.0.1\n        0         0\nready   \n")

    def guard(self, boot=None, port=None, wait=1):
        env = {**ENV, "DB_GUARD_PGDATA": str(self.data), "DB_GUARD_PORT": str(port or self.port), "DB_GUARD_WAIT": str(wait),
               "DB_GUARD_STATE": str(self.state), "DB_GUARD_NOTIFY": str(self.notify)}
        if boot is not None:
            env["DB_GUARD_BOOT"] = str(boot)
        return subprocess.run(["/bin/bash", str(GUARD)], env=env, capture_output=True, text=True, timeout=60)

    def messages(self):
        return self.sent.read_text().splitlines() if self.sent.exists() else []

    def moved(self):
        return list(self.tmp.glob("data.postmaster.pid.stale-*"))


@pytest.fixture
def pg(template, tmp_path):
    p = Pg(template, tmp_path)
    yield p
    p.stop()


@pytest.fixture
def other():
    """A running program that isn't Postgres and has taken over the old process number."""
    p = subprocess.Popen(["sleep", "120"])
    yield p.pid
    p.kill()
    p.wait()


NOW = int(time.time())


def test_old_lock_with_a_reused_number_is_moved_and_postgres_starts(pg, other):
    pg.write_lock(other, NOW - 90_000)
    pg.start()
    assert not pg.up(1.5)                       # the December 2026 outage: it never starts by itself
    r = pg.guard(boot=NOW - 3600, wait=8)
    assert r.returncode == 0, r.stdout + r.stderr
    assert pg.up() and len(pg.moved()) == 1     # kept, not deleted
    assert pg.moved()[0].read_text().startswith(f"{other}\n")
    assert len(pg.messages()) == 1 and "was stuck and has been restarted" in pg.messages()[0]
    assert not pg.state.exists()


def test_running_database_is_never_touched_even_if_it_looks_down_and_old(pg):
    pg.start()
    assert pg.up()
    before = pg.lock.read_text()
    with socket.socket() as s:                  # a port nobody answers on: the guard thinks it is down
        s.bind(("127.0.0.1", 0))
        r = pg.guard(boot=NOW + 90_000, port=s.getsockname()[1])
    assert r.returncode == 1 and "is Postgres" in r.stdout
    assert pg.lock.read_text() == before and not pg.moved() and pg.up(1)


@pytest.mark.parametrize("case", ["this boot", "unreadable", "empty", "missing", "dead process", "port in use"])
def test_anything_doubtful_is_left_alone_and_reported(pg, other, case):
    boot, s = NOW - 3600, None
    if case == "this boot":
        pg.write_lock(other, NOW - 60)
    elif case == "unreadable":
        pg.lock.write_text("garbage; rm -rf x\n\nnot a number\n")
    elif case == "empty":
        pg.lock.write_text("")
    elif case == "dead process":
        p = subprocess.Popen(["true"])
        p.wait()
        pg.write_lock(p.pid, NOW - 90_000)
    elif case == "port in use":
        pg.write_lock(other, NOW - 90_000)
        s = socket.create_server(("127.0.0.1", pg.port))
    before = pg.lock.read_text() if pg.lock.exists() else None
    r = pg.guard(boot=boot)
    if s:
        s.close()
    assert r.returncode == 1, r.stdout
    assert (pg.lock.read_text() if pg.lock.exists() else None) == before and not pg.moved()
    assert len(pg.messages()) == 1 and "the database is down" in pg.messages()[0]


def test_one_message_a_day_while_down_then_one_when_it_is_back(pg):
    pg.guard()
    pg.guard()
    assert len(pg.messages()) == 1
    first, last = pg.state.read_text().split()
    pg.state.write_text(f"{first} {int(last) - 86_500}")      # a day later
    pg.guard()
    assert len(pg.messages()) == 2 and pg.state.read_text().split()[0] == first
    pg.start()
    assert pg.up()
    assert pg.guard().returncode == 0 and pg.guard().returncode == 0
    assert len(pg.messages()) == 3 and "working again" in pg.messages()[2]
    assert not pg.state.exists()


def test_message_that_could_not_be_sent_is_tried_again_next_time(pg):
    (pg.tmp / "offline").touch()
    pg.guard()
    assert pg.messages() == []
    (pg.tmp / "offline").unlink()
    pg.guard()
    assert len(pg.messages()) == 1


def test_healthy_database_means_silence(pg):
    pg.start()
    assert pg.up()
    r = pg.guard()
    assert (r.returncode, r.stdout, pg.messages()) == (0, "", [])


def test_real_boot_time_is_read_on_a_mac(pg, other):
    if os.uname().sysname != "Darwin":
        pytest.skip("macOS only")
    pg.write_lock(other, NOW)
    assert "since the Mac last started" in pg.guard().stdout


def test_updater_runs_the_guard_before_anything_that_can_exit():
    text = (ROOT / "scripts" / "mac-mini-update.sh").read_text()
    assert text.index("scripts/db_guard.sh") < text.index("git pull --ff-only")
