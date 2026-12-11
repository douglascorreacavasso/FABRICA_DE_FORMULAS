#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
case "$(uname -s):$(uname -m)" in
Darwin:arm64) EXE="$HOME/Applications/FabricaDeFormulas.app/Contents/MacOS/FabricaDeFormulas"; NAME=FabricaDeFormulas-macOS-arm64.command;;
Darwin:x86_64) EXE="$HOME/Applications/FabricaDeFormulas.app/Contents/MacOS/FabricaDeFormulas"; NAME=FabricaDeFormulas-macOS-x64.command;;
Linux:x86_64) EXE="${XDG_DATA_HOME:-$HOME/.local/share}/FabricaDeFormulas/app/FabricaDeFormulas"; NAME=FabricaDeFormulas-Linux-x64.sh;;
*) echo 'Sistema ou arquitetura sem pacote homologado.' >&2; exit 2;; esac
if [ -x "$EXE" ]; then
  if bash ./verificar.sh; then exec "$EXE" "$@"; fi
  echo 'Verificação falhou. Dados serão preservados.'
  read -r -p 'Tentar reparo com pacote pré-compilado? [s/N] ' answer
  case "$answer" in s|S) ;; *) exit 1;; esac
fi
for INSTALL in "./$NAME" "./release/$NAME"; do
  if [ -f "$INSTALL" ]; then exec bash "$INSTALL" "$@"; fi
done
echo 'Pacote pré-compilado ausente. Este é o código-fonte, não um instalador.' >&2
echo 'Consulte a Release oficial: https://github.com/douglascorreacavasso/FABRICA_DE_FORMULAS/releases' >&2
exit 1
