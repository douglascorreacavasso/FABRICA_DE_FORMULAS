#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
case "$(uname -s)" in
Darwin) APP="$HOME/Applications/FabricaDeFormulas.app"; INSTALL=./Instalar-macOS.command; EXE="$APP/Contents/MacOS/FabricaDeFormulas";;
Linux) EXE="${XDG_DATA_HOME:-$HOME/.local/share}/FabricaDeFormulas/app/FabricaDeFormulas"; INSTALL=./Instalar-Linux.sh;;
*) echo 'Sistema não suportado'; exit 2;; esac
if [ -x "$EXE" ]; then
  if bash ./verificar.sh; then exec "$EXE" "$@"; fi
  echo 'Verificação falhou. Dados serão preservados.'
  read -r -p 'Tentar reparo agora? [s/N] ' answer
  case "$answer" in s|S) ;; *) exit 1;; esac
fi
exec bash "$INSTALL" "$@"
