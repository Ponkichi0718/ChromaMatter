#!/bin/bash
set -euo pipefail
trap 'printf "Packaging failed on line %s\n" "$LINENO" >&2' ERR
root="$RUNNER_TEMP/snorca13"
ci="$GITHUB_WORKSPACE/ci/snorca13"
native="$root/portable/native"
src="$root/cm-build/app/src/Snapmaker_Orca.app"
app="$root/package/Snorca CM.app"
res="$app/Contents/Resources"
extras="$root/extras"
artifact="Snorca-CM-v1.3-macos-arm64-app.zip"
test "$(uname -m)" = arm64
test -d "$src"
test ! -e "$app"
mkdir -p "$root/package" "$root/artifacts"
ditto "$src" "$app"
if [[ -L "$res" ]]; then unlink "$res"; fi
ditto "$native/resources" "$res"
test -d "$extras/resources/printers"
ditto "$extras/resources/printers" "$res/printers"
test -d "$extras/resources/images"
ditto "$extras/resources/images" "$res/images"
for name in Docs Guide; do
  test -d "$extras/$name"
  ditto "$extras/$name" "$res/$name"
  ln -s "../Resources/$name" "$app/Contents/MacOS/$name"
done
for name in LICENSE.txt THIRD_PARTY_NOTICES.txt licenses; do
  test -e "$extras/$name"
  ditto "$extras/$name" "$app/Contents/SharedSupport/$name"
done
for po in "$native"/localization/i18n/*/Snapmaker_Orca*.po; do
  locale_dir=$(basename "$(dirname "$po")")
  mkdir -p "$res/i18n/$locale_dir"
  msgfmt --check-format -o "$res/i18n/$locale_dir/Snapmaker_Orca.mo" "$po"
done
for resource in i18n/ja/Snapmaker_Orca.mo chromamatter/filament-catalogue.json Guide/index-ja.html Guide/index-en.html \
    images/ms_diagram_studio_handoff_en_dark.png images/ms_diagram_studio_handoff_ja_dark.png printers/ams_load.gcode printers/ams_unload.gcode; do
  test -s "$res/$resource" || { echo "Required resource not found: $resource" >&2; exit 1; }
done
python "$ci/guide.py" "$res/Guide"
python "$GITHUB_WORKSPACE/ci/snorca13/runtime.py" "$root" "$res"
lipo "$res/snapmaker_control_macos_arm64" -verify_arch arm64
test -x "$res/snapmaker_control_macos_arm64"
test -s "$res/snorca-mixlab/app/recipe-output.js"
test -s "$res/snorca-mixlab/app/model-editor.js"
source "$ci/install_helpers.sh"
install_helpers "$app"
for name in cm-import/cm-glb-import cm-paint-editor/cm-paint-editor cm-root-fit/cm-root-fit; do
  exe="$app/Contents/MacOS/$name"
  test -x "$exe"
  lipo "$exe" -verify_arch arm64
done
test -s "$app/Contents/SharedSupport/NativeNotices/LICENSE.txt"
cp "$root/SOURCE_PROOF.json" "$app/Contents/SharedSupport/SOURCE_PROOF.json"
python - "$app/Contents/Info.plist" <<'PY'
import plistlib,sys
from pathlib import Path
path=Path(sys.argv[1])
info=plistlib.loads(path.read_bytes())
assert info['CFBundleIdentifier']=='com.snapmaker.snapmaker-orca'
assert info['CFBundleExecutable']=='Snapmaker_Orca'
info.update(CFBundleDisplayName='Snorca CM',CFBundleName='Snorca CM',
            CFBundleShortVersionString='1.3.0',CFBundleVersion='1.3.0',LSMinimumSystemVersion='15.0')
for key in ('CFBundleURLTypes','CFBundleDocumentTypes'):
    info.pop(key,None)
path.write_bytes(plistlib.dumps(info))
PY
python - "$app" <<'PY'
from pathlib import Path
import plistlib,sys
app=Path(sys.argv[1])
info=plistlib.loads((app/"Contents/Info.plist").read_bytes())
assert app.name == "Snorca CM.app"
assert info["CFBundleDisplayName"] == info["CFBundleName"] == "Snorca CM"
program = (app/"Contents/MacOS"/info["CFBundleExecutable"]).read_bytes()
assert b"Snorca CM v1.3" in program and "Snorca CM v1.3β".encode("utf-8") not in program
for language in ("ja","en"):
    assert "Snorca CM v1.3" in (app/f"Contents/Resources/Guide/index-{language}.html").read_text(encoding="utf-8")
PY
codesign --force --sign - "$app"
codesign --verify --deep --strict --verbose=2 "$app" 2>"$root/artifacts/codesign.txt" || {
  tail -n 15 "$root/artifacts/codesign.txt" >&2
  exit 1
}
codesign -dv --verbose=4 "$app" 2>>"$root/artifacts/codesign.txt"
lipo "$app/Contents/MacOS/Snapmaker_Orca" -verify_arch arm64
file "$app/Contents/MacOS/Snapmaker_Orca" > "$root/artifacts/macho.txt"
# Use fresh profiles in the disposable runner. Exercise normal native 3MF input.
mkdir -p "$root/cli-data"
"$app/Contents/MacOS/Snapmaker_Orca" --help >"$root/artifacts/cli-help.txt" 2>&1
profiles=$(python "$ci/resolve_u1_profiles.py" "$res" "$root/cli-data")
filament="$root/cli-data/filament.json"
"$app/Contents/MacOS/Snapmaker_Orca" --datadir "$root/cli-data" --allow-newer-file \
  --load-settings "$profiles" --load-filaments "$filament;$filament;$filament;$filament" \
  --info "$root/checks/importer/catalogue_cmyk.3mf" \
  >"$root/artifacts/cli-cmyk-model.txt" 2>&1
grep -Eq '^number_of_facets[[:space:]]*=[[:space:]]*12([[:space:]]|$)' "$root/artifacts/cli-cmyk-model.txt"
ditto -c -k --sequesterRsrc --keepParent "$app" "$root/artifacts/$artifact"
(cd "$root/artifacts" && shasum -a 256 "$artifact" > SHA256SUMS)
cp "$root/SOURCE_PROOF.json" "$root/artifacts/"
cp "$root/PATCH_NORMALIZATION.json" "$root/artifacts/"
cp "$root/checks/importer/SMOKE_RESULT.json" "$root/artifacts/IMPORTER.json"
cp "$root/checks/editor/summary.json" "$root/artifacts/EDITOR.json"
cp "$root/checks/root-fit/summary.json" "$root/artifacts/CUT_HELPER.json"
python "$ci/regression.py" "$app/Contents/MacOS/Snapmaker_Orca" "$root"
python "$ci/wedge.py" "$app/Contents/MacOS/Snapmaker_Orca" "$root"
python "$ci/observe_window.py" "$app" "$root/artifacts"
python "$ci/build_record.py" "$root/artifacts"
