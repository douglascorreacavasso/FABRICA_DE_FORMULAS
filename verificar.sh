#!/usr/bin/env bash
set -eu
case "$(uname -s)" in
Linux) EXE="${XDG_DATA_HOME:-$HOME/.local/share}/FabricaDeFormulas/app/FabricaDeFormulas";;
Darwin) EXE="$HOME/Applications/FabricaDeFormulas.app/Contents/MacOS/FabricaDeFormulas";;
*) exit 2;; esac
[ -x "$EXE" ] || { echo 'Instale primeiro o aplicativo.'; exit 1; }
PROOF=$(mktemp); trap 'rm -f "$PROOF"' EXIT
MODE=--smoke-test; [ "${1:-}" != --ui ] || MODE=--ui-smoke-test
"$EXE" "$MODE" --smoke-output "$PROOF" & PID=$!
( sleep 150; kill -TERM "$PID" 2>/dev/null || true; sleep 5; kill -KILL "$PID" 2>/dev/null || true ) & WATCH=$!
RC=0; wait "$PID" || RC=$?; kill "$WATCH" 2>/dev/null || true; wait "$WATCH" 2>/dev/null || true
cat "$PROOF"; [ "$RC" = 0 ] && grep -q '^OK:' "$PROOF"
