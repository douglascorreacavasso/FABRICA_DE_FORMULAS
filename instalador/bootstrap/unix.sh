#!/usr/bin/env bash
# Installer embedded in self-extracting shell file; no source download required.
set -Eeuo pipefail
umask 077
OS=$(uname -s); ARCH=$(uname -m)
case "$OS:$ARCH" in Linux:x86_64|Darwin:x86_64|Darwin:arm64) ;; *) echo "Sistema/arquitetura não suportado: $OS $ARCH" >&2; exit 2;; esac
if [ "$OS" = Linux ]; then
  DATA="${XDG_DATA_HOME:-$HOME/.local/share}/FabricaDeFormulas"; BASE="$DATA/app"; REQ=requirements-linux.txt
else
  DATA="$HOME/Library/Application Support/FabricaDeFormulas"; BASE="$HOME/Applications/FabricaDeFormulas.app"; REQ=requirements-macos.txt
fi
mkdir -p "$DATA"; LOG="$DATA/install.log"
exec > >(tee -a "$LOG") 2>&1
STAGE=$(mktemp -d "${TMPDIR:-/tmp}/ff-setup.XXXXXXXX")
LOCK="$DATA/install.lock"
mkdir "$LOCK" || { echo 'Outra instalação em andamento. Se nenhuma estiver aberta, confira o log e remova a pasta install.lock.'; exit 1; }
trap 'rm -rf "$STAGE"; rmdir "$LOCK" 2>/dev/null || true' EXIT
trap 'echo "Instalação interrompida. Log: $LOG" >&2' ERR
export PYTHONNOUSERSITE=1 PIP_DISABLE_PIP_VERSION_CHECK=1
# Source tree comes from generated archive, whose paths are fixed by the packager.
PAYLOAD_LINE=$(awk '/^__FF_PAYLOAD__$/ {print NR+1; exit}' "$0")
[ -n "$PAYLOAD_LINE" ] || { echo 'Pacote incompleto'; exit 1; }
tail -n +"$PAYLOAD_LINE" "$0" | base64 --decode > "$STAGE/payload.tar.gz" 2>/dev/null || { tail -n +"$PAYLOAD_LINE" "$0" | base64 -D > "$STAGE/payload.tar.gz"; }
if [ "$OS" = Linux ]; then ACTUAL=$(sha256sum "$STAGE/payload.tar.gz" | cut -d ' ' -f 1); else ACTUAL=$(shasum -a 256 "$STAGE/payload.tar.gz" | cut -d ' ' -f 1); fi
[ "$ACTUAL" = '__FF_SHA256__' ] || { echo 'Falha na integridade do pacote'; exit 1; }
mkdir "$STAGE/src"; tar -xzf "$STAGE/payload.tar.gz" -C "$STAGE/src"
if [ "${1:-}" = --verify-payload ]; then echo 'Payload íntegro'; exit 0; fi
cd "$STAGE/src"
# Check a real desktop session before touching an existing installation.
if [ "$OS" = Linux ] && [ -z "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
  echo 'É necessária uma sessão gráfica Linux (ou xvfb-run para homologação).'; exit 2
fi
if [ "$OS" = Linux ]; then
  echo 'Preparando dependências nativas de Linux...'
  if command -v apt-get >/dev/null; then
    sudo apt-get update
    sudo apt-get install -y python3 python3-venv python3-pip libgl1 libegl1 libxkbcommon-x11-0 libxcb-cursor0 libnss3 libasound2t64 || sudo apt-get install -y python3 python3-venv python3-pip libgl1 libegl1 libxkbcommon-x11-0 libxcb-cursor0 libnss3 libasound2
  elif command -v dnf >/dev/null; then
    sudo dnf install -y python3 python3-pip mesa-libGL mesa-libEGL libxkbcommon-x11 xcb-util-cursor nss alsa-lib
  else
    echo 'Distribuição não homologada: use um sistema Debian/Ubuntu ou Fedora com sessão gráfica.'; exit 2
  fi
fi
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
export FF_BUILD_LOG="$DATA/build-detail.log"
try_python() {
  local py="$1"
  [ -x "$py" ] || return 1
  "$py" instalador/recovery.py --probe || return 1
  "$py" instalador/recovery.py --destination "$BASE" --work "$STAGE/work"
}
# Do not overwrite a running instance. Port check is conservative.
if command -v python3 >/dev/null; then
  python3 -c 'import socket,sys; s=socket.socket(); s.settimeout(.5); sys.exit(1 if s.connect_ex(("127.0.0.1",8765))==0 else 0)' || { echo 'Feche o aplicativo antes de atualizar.'; exit 1; }
fi
OK=0
for version in 3.13 3.12 3.11 3.14; do
  for py in "/Library/Frameworks/Python.framework/Versions/$version/bin/python$version" "$(command -v "python$version" || true)"; do
    [ -n "$py" ] || continue
    if try_python "$py"; then OK=1; break 2; fi
  done
done
if [ "$OK" = 0 ] && [ "$OS" = Linux ]; then
  if command -v python3 >/dev/null && try_python "$(command -v python3)"; then OK=1; fi
fi
if [ "$OK" = 0 ] && [ "$OS" = Darwin ]; then
  # Official signed Python packages; checksum from Python release page.
  for version in 3.13.17 3.14.11; do
    case "$version" in
      3.13.17) HASH=3053592af66128269efab37fe7851a4894920b27c442aeec99ce4d34d17c07e3;;
      3.14.11) HASH=ce89b7aaf6567e80fb08ff2e99626c5779ebf40cba81bcae477060a4b7eefbf9;;
    esac
    if ! curl --fail --location --proto '=https' --retry 3 --retry-delay 2 --max-time 600 -o "$STAGE/python.pkg" "https://www.python.org/ftp/python/$version/python-$version-macos11.pkg"; then continue; fi
    printf '%s  %s\n' "$HASH" "$STAGE/python.pkg" | shasum -a 256 -c - || { echo 'Integridade inválida'; exit 1; }
    pkgutil --check-signature "$STAGE/python.pkg" | grep -q 'Python Software Foundation' || { echo 'Assinatura inválida'; exit 1; }
    sudo /usr/sbin/installer -pkg "$STAGE/python.pkg" -target / || continue
    minor=${version%.*}
    if try_python "/Library/Frameworks/Python.framework/Versions/$minor/bin/python$minor"; then OK=1; break; fi
  done
fi
[ "$OK" = 1 ] || { echo "Nenhuma rota validada. Consulte $LOG. Instalação anterior preservada."; exit 1; }
if [ "$OS" = Darwin ]; then REL=Contents/MacOS/FabricaDeFormulas; else REL=FabricaDeFormulas; fi
echo '5/5 Criando integração com o sistema...'
if [ "$OS" = Linux ]; then
  APPDIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"; mkdir -p "$APPDIR"
  # Desktop entry requires escaping quotes, backslashes and percent signs.
  python3 - "$BASE" "$APPDIR" "$DATA" <<'PY'
import pathlib,sys
base,app,data=map(pathlib.Path,sys.argv[1:]); icon=data/'icone.png'; icon.write_bytes(pathlib.Path('assets/icone.png').read_bytes())
def q(s): return '"'+str(s).replace('\\','\\\\').replace('"','\\"').replace('`','\\`').replace('$','\\$').replace('%','%%')+'"'
(app/'fabricadeformulas.desktop').write_text('[Desktop Entry]\nType=Application\nName=Fábrica de Fórmulas\nExec='+q(base/'FabricaDeFormulas')+'\nIcon='+str(icon).replace('\\','\\\\')+'\nTerminal=false\nCategories=Science;Education;\n',encoding='utf-8')
PY
fi
printf 'Instalação concluída e teste de cálculo aprovado. Log: %s\n' "$LOG"
if [ "${1:-}" != --no-launch ]; then if [ "$OS" = Darwin ]; then open "$BASE"; else nohup "$BASE/$REL" >> "$DATA/desktop-launch.log" 2>&1 </dev/null & fi; fi
exit 0
__FF_PAYLOAD__
