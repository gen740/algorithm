#!/usr/bin/env bash
set -euo pipefail
# Same driver and build recipe as the original codelet experiment.
here=$(cd "$(dirname "$0")" && pwd)
release=${1:?FFTW 3.3.11 tarball}
repo=${2:?local FFTW git checkout}
out=${3:?new output directory}
mkdir "$out"
out=$(cd "$out" && pwd)
mkdir -p "$out/source/inputs"
cp "$here/reflect16.patch" "$out"
cp "$here/../source/build.sh" "$out/source"
cp "$here/source/kernel-test.c" "$here/../source/inputs/bench.cpp" "$out/source/inputs"
bash "$out/source/build.sh" "$release" "$repo" "$out/build"
cd "$out/build"
DYLD_LIBRARY_PATH="$PWD/candidate/.libs" ./test-neon
bash "$here/../source/run-m3.sh" "$out/original"
bash "$here/source/heldout.sh" "$out/heldout"
cp "$here/summary.py" "$out"
python3 "$out/summary.py"
