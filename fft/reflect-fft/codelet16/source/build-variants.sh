#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
# Work in a disposable copy of the previous configured candidate tree.
cd "$1"
out=$2
test -f dft/simd/common/reflect16.c
mkdir -p "$out"/{only,regss,count}
for v in only regss; do
 file=only.c
 if test "$v" = regss; then file=reflect16.c; fi
 cp "$src/$file" dft/simd/common/reflect16.c
 touch dft/simd/{avx2,avx2-128}/reflect16.c
 make -j6
 cp -L .libs/libfftw3.so.3 "$out/$v/"
done
clang -O3 -march=native -DHAVE_CONFIG_H -I. "$src/fixed.c" -L.libs -lfftw3 -lm -ldl -o "$out/probe"
for name in reflect16 t2{f,b}v_{2,4,8,16,32} t1{f,b}v_64 n{1,2}{f,b}v_{16,32,64} n1{f,b}v_128; do
 f=dft/simd/avx2/$name
 clang -O3 -march=native -ffp-contract=fast -mavx2 -mfma -DHAVE_CONFIG_H -I. -fPIC -S "$f.c" -o ../tmp.s
 python3 "$src/instrument.py" "$name" < ../tmp.s > ../inst.s
 clang -c -fPIC ../inst.s -o "dft/simd/avx2/.libs/$name.o"
 touch "$f.lo"
done
make -j6
cp -L .libs/libfftw3.so.3 "$out/count/"
