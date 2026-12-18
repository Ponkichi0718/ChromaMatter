#!/bin/bash
install_helpers() {
  local app="$1" helper folder
  mkdir -p "$app/Contents/Helpers"
  for helper in cm-glb-import cm-paint-editor cm-root-fit; do
    folder="$helper"
    if [[ "$helper" = cm-glb-import ]]; then folder=cm-import; fi
    ditto "$root/helper-build/dist/$helper.app" "$app/Contents/Helpers/$helper.app"
    mkdir -p "$app/Contents/MacOS/$folder"
    ln -s "../../Helpers/$helper.app/Contents/MacOS/$helper" "$app/Contents/MacOS/$folder/$helper"
    codesign --force --sign - "$app/Contents/Helpers/$helper.app"
    codesign --verify --deep --strict "$app/Contents/Helpers/$helper.app"
  done
}
