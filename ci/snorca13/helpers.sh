#!/bin/bash
set -euo pipefail
ci="$GITHUB_WORKSPACE/ci/snorca13"
root="$RUNNER_TEMP/snorca13"
source="$root/portable"
python -c 'import tkinter, platform; assert platform.machine() == "arm64"; print(tkinter.TkVersion)'
python -m pip install --only-binary=:all: -r "$ci/requirements.txt"
for pair in helpers/importer:cm-glb-import helpers/editor:cm-paint-editor tools/cut_fit:cm-root-fit; do
  folder=${pair%:*}
  name=${pair#*:}
  CM_HELPER_SOURCE="$source/$folder" CM_HELPER_NAME="$name" python -m PyInstaller \
    --noconfirm --workpath "$root/helper-build/work/$name" --distpath "$root/helper-build/dist" "$ci/helpers.spec"
done
