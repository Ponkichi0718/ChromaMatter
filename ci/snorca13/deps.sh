#!/bin/bash
set -euo pipefail
root="$RUNNER_TEMP/snorca13"
source_dir="$root/portable/native"
build_dir="$root/cm-build"
mkdir -p "$build_dir"
# CMake's execute_process(git rev-parse) inherits the configuring process's
# directory. Keep it in the actual nongit build tree when generating patches.
cd "$build_dir"
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then exit 1; fi
grep -q 'openssl-3.5.7' "$source_dir/deps/OpenSSL/OpenSSL.cmake"
cmake -S "$source_dir/deps" -B "$build_dir/deps" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64 \
  -DCMAKE_OSX_DEPLOYMENT_TARGET=12.0 -DOPENSSL_ARCH=darwin64-arm64-cc \
  -DDESTDIR="$build_dir/deps-install" -DDEP_DOWNLOAD_DIR="$build_dir/downloads" -DSLIC3R_SENTRY=OFF
if grep -Fq 'git apply --directory ../' "$build_dir/deps/build.ninja"; then
  echo 'Unexpected ExternalProject patch root in generated Ninja recipe.' >&2
  exit 1
fi
# Run the real ExternalProject download/extract/patch rules first. Each reverse
# check only succeeds on the actual, already-patched dependency sources.
cmake --build "$build_dir/deps" --parallel 1 --target \
  dep_OCCT-prefix/src/dep_OCCT-stamp/dep_OCCT-patch dep_OpenCV-prefix/src/dep_OpenCV-stamp/dep_OpenCV-patch
for name in OCCT OpenCV; do
  actual="$build_dir/deps/dep_${name}-prefix/src/dep_${name}"
  if [[ "$name" == OCCT ]]; then
    git -C "$actual" apply --reverse --check "$source_dir/deps/OCCT/0001-OCCT-fix.patch"
  else
    for patch in 0001-vs2022.patch 0002-clang19-macos.patch; do
      git -C "$actual" apply --reverse --check "$source_dir/deps/OpenCV/$patch"
    done
  fi
done
cmake --build "$build_dir/deps" --target deps --parallel 1
python "$GITHUB_WORKSPACE/ci/snorca13/collect_notices.py" "$build_dir/deps" "$build_dir/deps-notices"
