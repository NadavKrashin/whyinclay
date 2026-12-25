#!/bin/bash
# Is the app's Postgres up? Run by scripts/mac-mini-update.sh every 15 minutes.
#
# After an unclean restart Postgres leaves its lock file (postmaster.pid) behind. If macOS has meanwhile
# given the process number in it to another program, Postgres believes it is already running and refuses
# to start, for ever (December 2026: eight days without posts or backups). This moves such a file aside,
# and only when it cannot belong to a running Postgres. launchd then starts Postgres by itself.
#
# Alerts go straight to Telegram, because the app's own alerts are stored in the database.
# The DB_GUARD_* variables exist for tests/test_db_guard.py.
set -uo pipefail

DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$DIR" || exit 1   # the app reads its .env from here
PGDATA_DIR="${DB_GUARD_PGDATA:-/opt/homebrew/var/postgresql@16}"
PORT="${DB_GUARD_PORT:-5432}"
STATE="${DB_GUARD_STATE:-$DIR/data/state/db_down}"   # "<first seen down> <last alert sent>", only while down
WAIT="${DB_GUARD_WAIT:-45}"                          # seconds to give Postgres to come up
export PATH="/opt/homebrew/opt/postgresql@16/bin:/opt/homebrew/bin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:$PATH"

LOCK="$PGDATA_DIR/postmaster.pid"
NOW="$(date +%s)"

log() { printf '%s db_guard: %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*"; }

is_number() { [[ "$1" =~ ^[0-9]{1,12}$ ]]; }

db_up() { pg_isready -q -h 127.0.0.1 -p "$PORT" -t 3; }

wait_up() {
  local end=$((SECONDS + WAIT))
  until db_up; do
    [ "$SECONDS" -ge "$end" ] && return 1
    sleep 1
  done
}

boot_time() {
  if [ -n "${DB_GUARD_BOOT:-}" ]; then echo "$DB_GUARD_BOOT"; return; fi
  sysctl -n kern.boottime 2>/dev/null | sed -n 's/^{ sec = \([0-9]*\),.*/\1/p'
}

notify() {  # title, body; never prints the error itself, which can contain the bot token
  if [ -n "${DB_GUARD_NOTIFY:-}" ]; then "$DB_GUARD_NOTIFY" "$1" "$2"; return; fi
  WAITWHY_ROOT="$DIR" "$DIR/.venv/bin/python" - "$1" "$2" <<'PY'
import sys
try:
    from waitwhy.notify import send
    send("telegram", sys.argv[1], sys.argv[2])
except Exception as exc:
    print(f"db_guard: Telegram message not sent ({type(exc).__name__})")
    sys.exit(1)
PY
}

# Moves the lock file aside if, and only if, it was written before this Mac last started and its process
# number now belongs to a program that isn't Postgres. Sets REASON either way.
clear_stale_lock() {
  local before pid started boot comm
  if [ ! -f "$LOCK" ]; then REASON="There is no lock file, so something else stops Postgres."; return 1; fi
  before="$(cat "$LOCK" 2>/dev/null)"
  pid="$(sed -n 1p <<<"$before")"
  started="$(sed -n 3p <<<"$before")"
  boot="$(boot_time)"
  if ! is_number "$pid" || ! is_number "$started" || ! is_number "$boot"; then
    REASON="The lock file could not be read, so it was left alone."; return 1
  fi
  if [ "$started" -ge $((boot - 10)) ]; then
    REASON="The lock file was written since the Mac last started, so it was left alone."; return 1
  fi
  comm="$(ps -o comm= -p "$pid" 2>/dev/null)"
  if [ -z "$comm" ]; then
    REASON="The lock file is old but does not block Postgres, so something else stops it."; return 1
  fi
  case "$(basename -- "$comm")" in
    *postgres*|*postmaster*) REASON="Process $pid in the lock file is Postgres, so it was left alone."; return 1 ;;
  esac
  if ! command -v lsof >/dev/null || lsof -nP -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; then
    REASON="Something is using the database port (or it could not be checked), so the lock file was left alone."; return 1
  fi
  if [ "$(cat "$LOCK" 2>/dev/null)" != "$before" ]; then
    REASON="The lock file changed while it was being checked, so it was left alone."; return 1
  fi
  local aside="$PGDATA_DIR.postmaster.pid.stale-$(date +%Y%m%d-%H%M%S)"
  if ! mv -n "$LOCK" "$aside" || [ -e "$LOCK" ]; then REASON="The old lock file could not be moved."; return 1; fi
  log "moved a lock file from before the last restart (process $pid is now $(basename -- "$comm")) to $aside"
  REASON="An old lock file was moved aside, but Postgres still did not start."
}

if db_up; then
  if [ -f "$STATE" ]; then
    log "database is back"
    notify "Why in Clay: the database is working again" \
      "Posting has started again. Posts that were due while it was down go out now." && rm -f "$STATE"
  fi
  exit 0
fi

wait_up && exit 0          # e.g. the Mac has only just started

log "database is not answering on port $PORT"
REASON=""
if clear_stale_lock && wait_up; then
  log "database started"
  notify "Why in Clay: the database was stuck and has been restarted" \
    "A lock file left from before the Mac restarted kept it from starting. It was moved aside and the database is running again. Posts that were due in the meantime go out now."
  rm -f "$STATE"
  exit 0
fi
log "$REASON"

first="$NOW"; last=0
if [ -f "$STATE" ]; then
  read -r first last < "$STATE" || true
  is_number "$first" || first="$NOW"
  is_number "$last" || last=0
fi
if [ $((NOW - last)) -ge 86400 ]; then
  if notify "Why in Clay: the database is down" \
    "Nothing can be posted and no backups are made until it runs. Down since about $(date -r "$first" '+%d %b %H:%M' 2>/dev/null || date -d "@$first" '+%d %b %H:%M').
$REASON
On the Mac, see: tail /opt/homebrew/var/log/postgresql@16.log"; then
    last="$NOW"
  fi
fi
mkdir -p "$(dirname "$STATE")" && echo "$first $last" > "$STATE"
exit 1
