#!/usr/bin/env sh
set -eu
printf 'Remover o programa? Seus dados serão mantidos. [s/N] '; read ans
[ "$ans" = s ] || [ "$ans" = S ] || exit 0
case "$(uname -s)" in
Linux) rm -rf "${XDG_DATA_HOME:-$HOME/.local/share}/FabricaDeFormulas/app"; rm -f "${XDG_DATA_HOME:-$HOME/.local/share}/applications/fabricadeformulas.desktop";;
Darwin) rm -rf "$HOME/Applications/FabricaDeFormulas.app";;
*) exit 2;; esac
