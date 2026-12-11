#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
OS=$(uname -s); ARCH=$(uname -m)
[ "$OS" = '__SYSTEM__' ] && [ "$ARCH" = '__ARCH__' ] || { echo 'Instalador incompatível com este sistema/arquitetura.' >&2; exit 2; }
MODE=${1:-}; case "$MODE" in ''|--no-launch|--verify-payload) ;; *) echo 'Opção inválida'; exit 2;; esac
if [ "$OS" = Darwin ]; then DATA="$HOME/Library/Application Support/FabricaDeFormulas"; BASE="$HOME/Applications/FabricaDeFormulas.app"; NAME=FabricaDeFormulas.app; REL=Contents/MacOS/FabricaDeFormulas
else DATA="${XDG_DATA_HOME:-$HOME/.local/share}/FabricaDeFormulas"; BASE="$DATA/app"; NAME=FabricaDeFormulas; REL=FabricaDeFormulas; fi
mkdir -p "$DATA" "$(dirname "$BASE")"
LOG="$DATA/install-prebuilt.log"
exec > >(tee -a "$LOG") 2>&1
STAGE=$(mktemp -d "$(dirname "$BASE")/.ff-stage.XXXXXXXX")
LOCK="$DATA/install-prebuilt.lock"; OLD="$STAGE/previous"; MOVED=0; NEW=0; COMMITTED=0
if ! mkdir "$LOCK"; then rm -rf "$STAGE"; echo 'Outra instalação em curso ou lock remanescente. Confira o log.'; exit 1; fi
cleanup(){ local rc=$?; trap - EXIT; if [ "$COMMITTED" = 0 ]; then
 if [ "$NEW" = 1 ]; then rm -rf "$BASE" || rc=1; fi
 if [ "$MOVED" = 1 ]; then if ! mv "$OLD" "$BASE"; then echo "Backup preservado em $OLD"; rmdir "$LOCK"; exit 1; fi; fi
 fi; rm -rf "$STAGE"; rmdir "$LOCK"; exit "$rc"; }
trap cleanup EXIT
trap 'exit 130' INT; trap 'exit 143' TERM
LINE=$(awk '/^__FF_PAYLOAD__$/ {print NR+1; exit}' "$0"); [ -n "$LINE" ]
if [ "$OS" = Darwin ]; then tail -n +"$LINE" "$0" | base64 -D > "$STAGE/payload.tgz"; DIGEST=$(shasum -a 256 "$STAGE/payload.tgz" | cut -d ' ' -f1)
else tail -n +"$LINE" "$0" | base64 --decode > "$STAGE/payload.tgz"; DIGEST=$(sha256sum "$STAGE/payload.tgz" | cut -d ' ' -f1); fi
[ "$DIGEST" = '__SHA256__' ] || { echo 'Integridade inválida'; exit 1; }
if [ "$MODE" = --verify-payload ]; then echo 'Payload íntegro'; exit 0; fi
[ ! -L "$BASE" ] || { echo 'Destino simbólico não permitido'; exit 1; }
if command -v pgrep >/dev/null && pgrep -f "^$BASE/$REL( |$)" >/dev/null; then echo 'Feche o aplicativo antes de atualizar.'; exit 1; fi
if [ "$OS" = Linux ] && [ -z "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then echo 'Sessão gráfica necessária.'; exit 2; fi
# Official artifact is hashed; no dependency downloads and no compilation on target.
tar -xzf "$STAGE/payload.tgz" -C "$STAGE"
run_bounded(){
  "$@" & local pid=$!
  ( sleep 120 & local timer=$!; trap 'kill "$timer" 2>/dev/null || true; exit 0' TERM INT; wait "$timer"; kill -TERM "$pid" 2>/dev/null || true; sleep 5; kill -KILL "$pid" 2>/dev/null || true ) & local watchdog=$!
  local rc=0; wait "$pid" || rc=$?; kill "$watchdog" 2>/dev/null || true; wait "$watchdog" 2>/dev/null || true; return "$rc"
}
verify(){ local folder=$1 mode proof; for mode in smoke-test ui-smoke-test; do
 proof="$STAGE/$mode.txt"; rm -f "$proof"; run_bounded "$folder/$REL" "--$mode" --smoke-output "$proof"; grep -q '^OK:' "$proof"; done; }
verify "$STAGE/$NAME"
if [ -e "$BASE" ]; then mv "$BASE" "$OLD"; MOVED=1; fi
mv "$STAGE/$NAME" "$BASE"; NEW=1
verify "$BASE"
if [ "$OS" = Linux ]; then
 APPDIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"; mkdir -p "$APPDIR"
 ICON="$BASE/_internal/fabrica/icone.png"; [ -f "$ICON" ] || ICON="$BASE/fabrica/icone.png"
 # Escape characters with special meaning in desktop Exec values.
 E=${BASE//\\/\\\\}; E=${E//\"/\\\"}; E=${E//\$/\\\$}; E=${E//\`/\\\`}; E=${E//%/%%}
 printf '[Desktop Entry]\nType=Application\nName=Fábrica de Fórmulas\nExec="%s/FabricaDeFormulas"\nIcon=%s\nTerminal=false\nCategories=Science;Education;\n' "$E" "$ICON" > "$STAGE/shortcut"
 mv "$STAGE/shortcut" "$APPDIR/fabricadeformulas.desktop"
fi
COMMITTED=1
printf 'OK: instalação e execução verificadas. Log: %s\n' "$LOG"
if [ "$MODE" != --no-launch ]; then if [ "$OS" = Darwin ]; then open "$BASE"; else nohup "$BASE/$REL" >> "$DATA/desktop-launch.log" 2>&1 </dev/null & fi; fi
exit 0
__FF_PAYLOAD__
