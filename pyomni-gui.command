#!/bin/bash
launcher_dir="$(cd -- "$(dirname -- "$0")" && pwd)" || exit 1
if (( $# || EUID == 0 )) || [[ ! -e $HOME/.config/PyOmniToolbox && -d $HOME/.config/PersonalScripts ]]; then
    exec /bin/bash "$launcher_dir/pyomni-gui.sh" "$@"
fi
nohup /bin/bash "$launcher_dir/pyomni-gui.sh" </dev/null >/dev/null 2>&1 &
