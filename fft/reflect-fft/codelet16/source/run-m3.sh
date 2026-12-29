#!/usr/bin/env bash
# Run from the output of build.sh on Apple M3 Max. Use a fresh result directory.
set -euo pipefail
export LC_ALL=C OMP_NUM_THREADS=1
test "$(uname -m)" = arm64
test "$(sysctl -n machdep.cpu.brand_string)" = "Apple M3 Max"
out=${1:?usage: run-m3.sh NEW_RESULT_DIRECTORY}
mkdir "$out"
mkdir -p "$out/auto/regss"
stock=stock/.libs/libfftw3.3.dylib
patch=candidate/.libs/libfftw3.3.dylib
{
    sysctl -n machdep.cpu.brand_string
    uname -srm
    clang --version | head -2
    shasum -a 256 "$stock" "$patch" paired
    DYLD_LIBRARY_PATH="$PWD/candidate/.libs" ./test-neon
} > "$out/checks.txt"
rows=$out/auto/regss/rows.csv
plans=$out/auto/regss/plans.csv
echo 'seed,n,sign,mode,round,patched_first,loops,reflect,before_ns,after_ns,relative_l2' > "$rows"
echo 'seed,n,sign,mode,patched,order,planning_ms,add,mul,fma,plan' > "$plans"
for seed in 134117 133657 147409 104849 181123 139547 109871 120371 153521 179543; do
    ./paired "$stock" "$patch" "$seed" 20 2 256 512 1024 4096 >>"$rows" 2>>"$plans"
    echo "Completed $seed"
done
