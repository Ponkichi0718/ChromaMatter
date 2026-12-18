#!/bin/bash
set -euo pipefail
stage=${1:?Expected preflight, deps, or app}
root="$RUNNER_TEMP/snorca13"
config="$GITHUB_WORKSPACE/ci/snorca13"
source_dir="$root/portable/native"
build_dir="$root/cm-build"
deps_dir="$build_dir/deps-install"
export MACOSX_DEPLOYMENT_TARGET=12.0
export CMAKE_BUILD_PARALLEL_LEVEL=2
test "$(uname -m)" = arm64
mkdir -p "$build_dir" "$root/artifacts"
# Keep source and ExternalProject builds outside the build-config Git checkout.
# Then upstream OCCT/OpenCV git-apply steps use their own source directory and
# need no old 2.3.6 dependency recipe or patch-root rewrite.
if git -C "$build_dir" rev-parse --show-toplevel >/dev/null 2>&1; then
  printf 'Dependency build must be outside a Git checkout.\n' >&2
  exit 1
fi
source "$config/install_helpers.sh"
case "$stage" in
  preflight)
    app="$root/preflight/HelperCheck.app"
    test ! -e "$app"
    mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
    xcrun clang -arch arm64 -mmacosx-version-min=12.0 -x c -o "$app/Contents/MacOS/HelperCheck" - <<'C'
int main(void) { return 0; }
C
    python - "$app/Contents/Info.plist" <<'PY'
import plistlib, sys
with open(sys.argv[1], 'wb') as stream:
    plistlib.dump({'CFBundleExecutable': 'HelperCheck', 'CFBundlePackageType': 'APPL',
                  'CFBundleIdentifier': 'app.chromamatter.orca.helpercheck',
                  'CFBundleVersion': '1', 'LSMinimumSystemVersion': '15.0'}, stream)
PY
    install_helpers "$app"
    codesign --force --sign - "$app"
    codesign --verify --deep --strict "$app"
    "$app/Contents/MacOS/cm-import/cm-glb-import" --help
    "$app/Contents/MacOS/cm-paint-editor/cm-paint-editor" --help
    python "$config/importer_smoke.py" \
      --importer "$app/Contents/MacOS/cm-import/cm-glb-import" \
      --output "$root/checks/importer" --catalogue "$source_dir/resources/chromamatter/filament-catalogue.json"
    python "$config/editor_smoke.py" \
      --editor "$app/Contents/MacOS/cm-paint-editor/cm-paint-editor" \
      --output "$root/checks/editor"
    python "$config/root_smoke.py" "$app/Contents/MacOS/cm-root-fit/cm-root-fit" "$root/checks/root-fit"
    ;;
  deps)
    bash "$config/deps.sh"
    ;;
  app)
    cmake -S "$source_dir" -B "$build_dir/app" -G Ninja \
      -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64 \
      -DCMAKE_PROJECT_INCLUDE="$config/compat.cmake" \
      -DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache \
      -DCMAKE_OSX_DEPLOYMENT_TARGET=12.0 -DCMAKE_MACOSX_BUNDLE=ON \
      -DCMAKE_PREFIX_PATH="$deps_dir/usr/local" -DSLIC3R_STATIC=ON \
      -DSLIC3R_PCH=ON -DSLIC3R_SENTRY=OFF -DBUILD_TESTS=OFF \
      -DORCA_TOOLS=OFF -DSLIC3R_DESKTOP_INTEGRATION=OFF -DBBL_RELEASE_TO_PUBLIC=1
    cmake --build "$build_dir/app" --target Snapmaker_Orca --parallel 2 -- -k 8
    source_app="$build_dir/app/src/Snapmaker_Orca.app"
    test -d "$source_app"
    notices="$source_app/Contents/SharedSupport/NativeNotices"
    mkdir -p "$notices"
    cp "$source_dir/LICENSE.txt" "$notices/LICENSE.txt"
    python "$config/collect_notices.py" "$source_dir" "$notices/native-source"
    ditto "$build_dir/deps-notices" "$notices/downloaded-native-dependencies"
    ;;
  *) printf 'Unknown stage: %s\n' "$stage" >&2; exit 2 ;;
esac
