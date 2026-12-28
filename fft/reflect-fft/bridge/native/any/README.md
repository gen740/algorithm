# Arbitrary-length complex FFT benchmarks

We tuned lengths 1,024 and 65,536 for the Apple M3 Max and Intel Core i9-9880H. At other lengths fixed plans also let you compare both implementations with FFTW. The transform is a double-precision, positive-exponent, unnormalized one-dimensional complex DFT. It preserves the input and returns all bins in natural order.

[Reproduction commands](REPRODUCE.md) · [Joint paper](../../../paper/main.pdf) · [AVX2 design and counts](x86_64/AVX_NOTES.md)

## Comparing register layouts at 22,240 operations

The [fixed schedule](x86_64/exact/scheduled/README.md) checks every arithmetic lane in the linked machine code. On one Core i9-9880H thread the median speedup over the earlier AVX2 code was 1.081× for split and 1.054× for interleaved data. The fastest of four FFTW modes won in both layouts. [Five runs](x86_64/exact/scheduled/strict/pooled.csv)

```sh
d=bridge/native/any/x86_64/exact/scheduled
python3 -B "$d/check_saved.py"
work=$(mktemp -d)
taskset -c 6 python3 -B "$d/strict.py" --runs 5 --out "$work/strict"
python3 -B "$d/report.py" "$work/strict"
```

## Comparing the original 22,240-operation circuit with AVX2

The [specialized 1,024-point AVX2 code](x86_64/exact/README.md) vectorizes the same circuit within one transform. Both versions cost 22,240 operations or 40,218 conventional FLOPs. [Separate measurements](x86_64/exact/results/summary.csv) include Flat and four FFTW modes. The arbitrary-length benchmark retains the earlier implementation as the `--exact` control.

```sh
d=bridge/native/any/x86_64/exact
work=$(mktemp -d)
python3 -B "$d/verify.py"
taskset -c 6 python3 -B "$d/run.py" --out "$work/compare"
cat "$work/compare/summary.csv"
```

## Running the benchmark

Use Apple Silicon macOS or x86-64 Linux with AVX2 and FMA3. Install Python 3.13 or later, a C++23 compiler (tested with Clang 21), double-precision FFTW headers and libraries, and Accelerate on macOS. Override the compiler with `CXX` and directories with `FFTW_INCLUDE` and `FFTW_LIBRARY`.

Run from the FFT project root. Supply a new directory for `--out` or omit it to use a temporary directory.

```sh
d=bridge/native/any
work=$(mktemp -d)
python3 -B "$d/run.py" 257 323 1000 1024 --planner measure --out "$work/quick"
python3 -B "$d/audit.py" "$work/quick"
cat "$work/quick/modes.csv"
python3 -B "$d/run.py" --check --sanitize 1 7 16 17 143 257 323 509 1024 65537
```

To repeat the Intel measurements at both sizes on Linux, replace CPU 6 with an available core.

```sh
taskset -c 6 python3 -B "$d/run.py" --initial --avx --exact --control "$d/results/plans.csv" \
  --planner all --seed 4381051 1024 65536 --out "$work/tuned"
python3 -B "$d/audit.py" "$work/tuned"
cat "$work/tuned/modes.csv"
```

- Both implementations default to plan 0. With `--avx`, Linux uses fixed `tuned_x86` plans at 1,024 and 65,536 points. Other cases use the first plan in a list including four-lane variants.
- `--planner estimate|measure|patient|exhaustive|all` selects FFTW planning (default measure). Each mode in all starts with cleared wisdom and no time limit. Planning alone may take tens of minutes.
- `--replay` matches three historical plans by number and name. `--initial` selects the configuration before the odd-product extension. Use the direct commands above for the current fixed plans.
- All lengths, including internal ones, must lie between 1 and 2³⁰−1. Bluestein needs workspace of length at least 2N−1. Available memory limits practical sizes.

## Measurements

| CSV method | Implementation |
|---|---|
| selected | Current fixed plan or replayed historical plan |
| diamond | Older control using Diamond kernels, explicit rotations and the same outer decomposition |
| previous | Earlier two-lane fixed implementations at 1,024 and 65,536 |
| narrow | Historical two-lane plan from `--control` |
| avx1024 | Four-lane control with the original 16 × 8 × 8 decomposition |
| exact | Full 1,024-point circuit at 22,240 operations, enabled by `--exact` |
| pre_crt | Earlier default for products of coprime odd factors |
| dedicated | Additional historical control and its replay |
| fftw, fftw_* | Input-preserving guru split or interleaved FFTW_BACKWARD |
| vdsp_fft, vdsp_dft | Apple Accelerate when setup succeeds on macOS |

Defaults are one thread, both layouts, three inputs and nine rounds, targeting 3 ms per method per measurement. Each round shuffles execution order and reuses buffers. Times include permutations, convolution, layout conversion and output corrections. Setup and verification are excluded.

- `modes.csv` records FFTW planning and execution times. Each size and layout uses the mode with the lowest median execution time across trials. `fftw_over_method` is the median paired ratio of FFTW time to method time. Values above one favor the method. `fftw_wins` counts rounds won by the method.
- `summary.csv` reports median time per transform (`median_us`) and the ratio against the fastest external library including vDSP (`external_over_method`). See `plans.csv` for plans and setup, `rows.csv` for round times and errors, and `build.json` and `versions.txt` for the environment.

## Archived runs

| Conditions | Original 19 lengths × 2 layouts | Additional 12 odd products × 2 layouts |
|---|---|---|
| Earlier PATIENT only | [results](results/summary.csv) | [revision](revision/summary.csv) |
| Four modes on Mac | [four_modes](four_modes/modes.csv) | [four_odd](four_odd/modes.csv) |
| Historical plans on Mac | [fixed_modes](fixed_modes/modes.csv) | [fixed_odd](fixed_odd/modes.csv) |
| Same plans on Intel | [x86_modes](x86_modes/modes.csv) | [x86_odd](x86_odd/modes.csv) |

We added odd products after seeing the result at 323 and report them separately from the original 38 conditions. Intel [earlier AVX2 runs](avx_modes/modes.csv) and [fixed plans](tuned/modes.csv) also have separate summaries. Load logs cover [Mac](mac_load.csv), [Intel replay](x86_load.csv), [earlier AVX2](avx_load.csv) and [fixed plans](tuned_load.csv).

## Using a fixed plan in C++

```cpp
#include "bridge/native/any/plan.hpp"
#include <vector>
int main() {
    constexpr std::size_t n = 323;
    std::vector<double> x(2*n), y(2*n);
    x[0] = 1;
    auto plan = abfft::any::make_plan(n, true);
    plan->run(x.data(), y.data());
}
```

```sh
d=bridge/native/any
clang++ -std=c++23 -O3 -mcpu=native -ffp-contract=off -I. example.cpp \
  "$d/plan.cpp" "$d/generic.cpp" "$d/power.cpp" "$d/smooth.cpp" "$d/odd_dev/odd.cpp" -o example
```

This example targets macOS. On Linux replace `-mcpu=native` with `-march=native -I"$d/x86_64"`. No FFTW or Accelerate linkage is needed. Use disjoint input and output arrays of 2N doubles. A true second argument interleaves real and imaginary parts. False places N reals before N imaginary parts. Each concurrent thread needs its own plan for scratch space.

For the two tuned Intel sizes call [the dedicated API](x86_64/AVX_NOTES.md) `abfft::any::tuned_x86(n, packed)`. To reuse a historical numeric code, match the build configuration, call `make_plan(n, packed, legacy, code)` and check `plan->label()`. Setting `legacy=true` selects Diamond.

## Reproduction and verification

Run from this directory.

```sh
python3 -B audit.py
python3 -B audit.py tuned
python3 -B verify_plans.py | cmp - counts.csv
python3 -B verify_plans.py four_modes four_odd fixed_modes fixed_odd x86_modes x86_odd avx_modes | cmp - four_counts.csv
python3 -B verify_plans.py tuned | cmp - tuned_counts.csv
python3 -B verify_avx.py avx_modes tuned
python3 -B stability.py four_modes fixed_modes x86_modes avx_modes tuned
python3 -B ../tiled/verify_stages.py
```

- `audit.py` rechecks plans, round pairings, fastest modes and time ratios.
- [Counts](counts.csv) and [Intel counts](tuned_counts.csv) include additions and subtractions, multiplications, FMAs, totals and conventional FLOPs. `verify_plans.py` checks kernel coefficients, stage composition, Rader permutations and Bluestein coefficients and workspace lengths. It counts all active data lanes and excludes input-independent preparation, unused lanes, memory moves and gate signs. This checks formulas against source, without formally verifying machine code or memory safety.
- [Numerical checks](checks/current/checks.txt) and [Intel checks](checks/tuned/checks.txt) compare every output with FFTW. FFTW is checked against a compensated direct DFT at every frequency through 1,024 points and at 32 frequencies above that. Unwritten outputs, nonfinite values, modified inputs and relative L₂ errors of at least 10⁻¹⁰ fail.
- The 16-point add/subtract count was corrected from 120 to 136. The previous fast fixed 1,024-point implementation costs 26,368 operations or 41,216 FLOPs. Timings are unchanged.
- Development alternatives and slower cases for [powers of two](power_dev/README.md), [mixed radix](smooth_dev/NOTES.md) and [coprime odd factors](odd_dev/NOTES.md) use different measurement conditions.
