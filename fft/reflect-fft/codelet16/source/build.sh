#!/usr/bin/env bash
# Build matched FFTW trees. Use a fresh output directory outside any Git tree.
set -euo pipefail
if [ "$#" != 3 ]; then
    echo "usage: $0 fftw-3.3.11.tar.gz fftw.git fresh-output-directory" >&2
    exit 2
fi
release=$1
repo=$2
src=$(cd "$(dirname "$0")" && pwd)
base=a7b679c528330cf6258253d6dcf5ec90552e6c93
sha=5630c24cdeb33b131612f7eb4b1a9934234754f9f388ff8617458d0be6f239a1
export CC=${CC:-clang} CXX=${CXX:-clang++} LC_ALL=C
opts=(--disable-static --enable-shared --disable-doc --disable-fortran)
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64)
    opts+=(--enable-neon)
    arch=-mcpu=native
    library=libfftw3.3.dylib
    simd=(neon)
    digest=$(shasum -a 256 < "$release")
    ;;
  Linux-x86_64)
    opts+=(--enable-sse2 --enable-avx --enable-avx2)
    arch=-march=native
    library=libfftw3.so.3
    simd=(avx2 avx2-128)
    digest=$(sha256sum < "$release")
    ;;
  *) echo 'Supported hosts: Linux x86-64 and macOS arm64' >&2; exit 2 ;;
esac
test "${digest%% *}" = "$sha" || { echo "Unexpected FFTW archive" >&2; exit 1; }
export CFLAGS="-O3 $arch -ffp-contract=fast"
mkdir "$3"
out=$(cd "$3" && pwd)
git -C "$repo" archive -o "$out/upstream.tar" "$base"
for which in stock candidate; do
    tree=$out/$which
    mkdir "$tree"
    tar xzf "$release" --strip-components 1 -C "$tree"
    tar xf "$out/upstream.tar" -C "$tree"
    (
        cd "$tree"
        if [ "$which" = candidate ]; then
            patch -p1 < "$src/../reflect16.patch"
            if [ "$arch" = -march=native ]; then opts+=(--disable-dependency-tracking); fi
        fi
        touch ChangeLog
        autoreconf -fi >bootstrap.log 2>&1
        if [ "$which" = candidate ]; then
            ./configure "${opts[@]}" --enable-maintainer-mode >regen.log 2>&1
            make -C dft/simd/common codlist.c >>regen.log 2>&1
            for makefile in dft/simd/*/Makefile; do
                if [ "$makefile" != dft/simd/common/Makefile ]; then
                    make -C "${makefile%/Makefile}" reflect16.c >>regen.log 2>&1
                fi
            done
            grep -q 'SOLVTAB(XSIMD(codelet_reflect16))' dft/simd/common/codlist.c
        fi
        ./configure "${opts[@]}" >configure.log 2>&1
        make -j"${JOBS:-8}" >make.log 2>&1
        test -f ".libs/$library"
    )
done
cd "$out"
extra=()
if [ "$arch" = -march=native ]; then
    extra+=(-mavx2 -mfma)
fi
for isa in "${simd[@]}"; do
    "$CC" -O3 "$arch" -ffp-contract=fast ${extra[@]+"${extra[@]}"} -DHAVE_CONFIG_H \
        -Icandidate -Icandidate/dft/simd/common "-DSIMD_HEADER=\"simd-support/simd-$isa.h\"" \
        "$src/inputs/kernel-test.c" -Lcandidate/.libs -lfftw3 -lm -o "test-$isa"
done
"$CXX" -std=c++20 -O3 "$arch" -Icandidate/api "$src/inputs/bench.cpp" -ldl -pthread -o paired
