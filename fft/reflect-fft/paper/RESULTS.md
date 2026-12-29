# Bridge and Reflect · Supplementary results

[Paper, p. 10](main.pdf#page=10) · [Recompute the timings](README.md#radix-16-codelets) · [Patches and raw data](../codelet16/README.md) · [Reflect overview](../README.md)

## 1,024-point forward FFT

We compared stock FFTW with [tuned radix-16 codelets](../codelet16/README.md#tuned-codelets) under `FFTW_MEASURE`. **Reduction** gives the time saved relative to stock. **Reflect plans** counts how often the planner selected Reflect in ten independent runs.

| CPU | Patch | Stock (µs) | Patched (µs) | Reduction | Reflect plans |
|---|---|---:|---:|---:|---:|
| [Apple M3 Max](../codelet16/neon-fcma/README.md) | Radix-16 | 1.319 | 1.242 | **5.80%** | 10/10 |
| [AMD EPYC 9B45 (Turin)](../codelet16/native-x86/README.md) | Radix-16 | 0.838 | 0.822 | **1.83%** | 10/10 |
| [Intel Xeon 6985P-C (Granite Rapids)](../codelet16/native-x86/README.md) | Radix-16 | 1.062 | 0.989 | **3.50%** | 10/10 |

All runs used a single thread, interleaved doubles and separate input and output arrays. Planning time is excluded. For each process we take the median of 20 paired timings and of the 20 reductions $1-t_{patched}/t_{stock}$. We then take the median of each statistic across ten processes. The reduction can differ from the ratio of the displayed medians.

[Apple timings at other lengths](../codelet16/neon-fcma/README.md) · [x86 comparisons](#radix-16-codelets) · [Standalone kernels](#standalone-kernels) · [Arithmetic counts](#arithmetic-counts) · [Circuit checks](#circuit-checks)

## Radix-16 codelets

The [AArch64 patch](../codelet16/neon-fcma/reflect16.patch) uses FCMLA and compact twiddle tables. A [second set of ten processes](../codelet16/neon-fcma/README.md) on the same M3 Max gave a 7.00% reduction at 1,024 points.

The [x86-64 patch](../codelet16/native-x86/wr.patch) specializes a row stride of 128 doubles and uses signed fused operations for quarter turns. We compiled FFTW locally on each VM with Clang 21.1.8 and `-O3 -march=native -ffp-contract=fast`. FFTW's dedicated AVX-512 codelets were disabled. Four pilot seeds selected the same variant on both CPUs. Ten new seeds tested it against stock and separately against the previous AVX2 codelets. Each cell below gives the median paired reduction in forward MEASURE execution time.

| N | Turin vs stock | Turin vs previous | Granite Rapids vs stock | Granite Rapids vs previous |
|---:|---:|---:|---:|---:|
| 256 | 0.10% | 0.44% | 7.25% | 2.44% |
| 512 | 0.35% | 0.21% | 6.38% | 1.59% |
| 1,024 | 1.83% | 0.64% | 3.50% | 1.77% |
| 4,096 | 3.69% | 0.80% | 1.88% | −0.50% |

At 1,024 points the tuned codelets beat the previous version in 8/10 processes on Turin and 10/10 on Granite Rapids. At 4,096 points on Granite Rapids the new version took 0.50% longer than the previous version. The [native build logs and measurements](../codelet16/native-x86/README.md) also cover ESTIMATE and the inverse transform.

## Arithmetic counts

At 1,024 points, Reflect saves 3,650 gates over Linzer–Feig and 402 over refined Bridge. For $m\ge4$, the saving over refined Bridge is $\mathcal{B}_m-\mathcal{R}_m=\tfrac{19}{48}N-\tfrac92+\tfrac76(-1)^m$ by subtraction. The relative saving tends to zero as $N$ grows.

**Table 3.** Operations for a complex DFT. Each FMA counts once. Reflect uses `short`. [Walsh construction](../bridge/BASE-CASES.md)

| N | Reflect | Refined Bridge | Elementary Bridge | Walsh | Linzer–Feig |
|:---|---:|---:|---:|---:|---:|
| 16 | **124** | 127 | 134 | 128 | 144 |
| 32 | **316** | 323 | 341 | 328 | 372 |
| 64 | **774** | 796 | 830 | 808 | 912 |
| 256 | **4,270** | 4,368 | 4,510 | 4,500 | 5,008 |
| 1,024 | **21,838** | 22,240 | 22,814 | 23,120 | 25,488 |
| 4,096 | **106,446** | 108,064 | 110,366 | 112,972 | 123,792 |
| 8,192 | **232,000** | 235,237 | 239,845 | 246,432 | 269,428 |
| 65,536 | **2,314,702** | 2,340,640 | 2,377,502 | 2,463,044 | 2,679,696 |
| N log₂ N coefficient | **7/3** | 7/3 | 7/3 | 5/2 | 8/3 |

### Conventional FLOPs

At 1,024 points, Reflect uses 1,024 fewer additions or subtractions and 622 more FMAs than refined Bridge (Table 4). Counting each FMA twice gives Reflect 220 more FLOPs for these schedules. A different [Reflect schedule](../reflect/reference.csv), `flops`, uses 22,180 gates and 39,924 FLOPs. At 65,536 points, `short` uses 4,390,006 FLOPs and refined Bridge uses 4,343,130.

**Table 4.** Reflect (`short`) and refined Bridge at 1,024 points. An FMA counts as two conventional FLOPs.

| Circuit | Add/sub | FMA | Gates | FLOPs |
|:---|---:|---:|---:|---:|
| Reflect | 3,238 | 18,600 | 21,838 | 40,438 |
| Bridge | 4,262 | 17,978 | 22,240 | 40,218 |

## Circuit checks

The [Reflect matrix check](../reflect/matrix.py) compares all 4,194,304 real coefficients of the 1,024-point program with the DFT in exact arithmetic. The [graph audit](../reflect/audit.py) compares the real, paired and complex gate counts with the Lean recurrences at powers of two through 16,384. For Bridge, the [exact matrix check](../bridge/cyclotomic.py) covers powers of two from 2 to 1,024, and a [structural check](../bridge/check.py) reaches 65,536. For the mixed-length results, we [tested](mixed.csv) every real basis vector in floating point and compared every matrix entry in two prime fields. For five odd factors, the generated Bridge counts matched the mixed recurrence at [26 lengths beyond the 15 base cases](../bridge/appendix/recurrence.csv).

### Numerical comparisons

On one seeded input per size, the relative $\ell_2$ errors of Reflect against a [50-digit radix-two reference](../reflect/check_accuracy.py) were $7.35\times10^{-16}$ at 1,024 and $3.34\times10^{-15}$ at 65,536. For [Bluestein's construction](check_lengths.py), we compared both kernels with direct summation on the same 72 seeded inputs, one per length. The largest relative errors were $1.49\times10^{-15}$ for Bridge and $2.13\times10^{-15}$ for Reflect, both at the prime length 1,009.

## Standalone kernels

[Apple comparison](../reflect/neon/README.md) · [Native benchmarks](../bridge/native/any/REPRODUCE.md)

The [1,024-point Reflect kernel on the Apple M3 Max](../reflect/neon/README.md) uses both NEON lanes for one transform. Its 9,300 vector FMAs and 1,619 vector additions or subtractions account for all 21,838 real operations. The [tiled kernels](../bridge/native/README.md) use short FFTs in a Cooley--Tukey decomposition, with stages of lengths $16,8,8$ at 1,024 points and $8,16,32,16$ at 65,536 points.

**Table 5.** Median single-threaded times for positive-exponent complex DFTs in double precision, excluding planning. Ratios are paired medians of FFTW time divided by kernel time. Values above one favor the kernel. Split layouts store real and imaginary parts separately.

| CPU | Layout | N | Kernel | Gates | Ours (µs) | FFTW (µs) | Ratio |
|:---|---:|---:|---:|---:|---:|---:|---:|
| Core i9 | split | 1,024 | Bridge | 22,240 | 2.543 | 1.343 | 0.531 |
| Core i9 | interleaved | 1,024 | Bridge | 22,240 | 2.635 | 1.325 | 0.503 |
| M3 Max | split | 1,024 | Reflect | 21,838 | 1.605 | 1.410 | 0.882 |
| M3 Max | interleaved | 1,024 | Reflect | 21,838 | 1.267 | 1.439 | 1.149 |
| M3 Max | split | 1,024 | Bridge | 22,240 | 1.736 | 1.410 | 0.812 |
| M3 Max | interleaved | 1,024 | Bridge | 22,240 | 2.201 | 1.439 | 0.655 |
| M3 Max | split | 1,024 | Tiled | 26,368 | 1.150 | 1.410 | 1.226 |
| M3 Max | interleaved | 1,024 | Tiled | 26,368 | 1.325 | 1.439 | 1.091 |
| M3 Max | split | 65,536 | Tiled | 2,920,448 | 266.25 | 370.10 | 1.376 |
| M3 Max | interleaved | 65,536 | Tiled | 2,920,448 | 269.61 | 278.21 | 1.065 |

For each case we chose the FFTW mode with the lowest median execution time among ESTIMATE, MEASURE, PATIENT and EXHAUSTIVE. The [Core i9-9880H AVX2 runs](../bridge/native/any/x86_64/exact/scheduled/strict/pooled.csv) used 135 matched rounds per layout. On the M3 Max we used [168 rounds across eight processes](../reflect/neon/results/rows.csv) at 1,024 points and [27 rounds](../bridge/native/any/fixed_modes/summary.csv) at 65,536. On the M3 Max at 1,024 points, Reflect was fastest for interleaved data and the tiled kernel was fastest for split data. Reflect needs extra lane loads and stores for split arrays. In an earlier comparison across 19 lengths and two layouts, the two-lane plans were faster than FFTW in 33 of 38 cases on the M3 Max and [6 of 38 on the i9](../bridge/native/any/x86_modes/modes.csv).

### Two transforms at once

A separate [M3 Max experiment](../bridge/native/batch/README.md) placed one 1,024-point Bridge transform in each NEON lane, preserving 22,240 gates per transform. Over 51 rounds, the median time per transform was 1.487 µs versus 2.462 µs for FFTW guru (PATIENT) with the same strides, a paired speedup of $1.65\times$. With the inputs already in separate contiguous arrays, FFTW took 1.418 µs.

## Full FFTW solver

<details>
<summary>Separate experiment with the complete 21,838-operation circuit (Table 6)</summary>

At 1,024 points on the M3 Max, forward MEASURE selected this solver in 10/10 plans. Median time fell from 1.334 to 1.247 µs (6.64% median paired reduction across processes). Table 6 pools pairs across processes. [Raw timings](https://github.com/gen740/fftw/blob/4dc458a606685f3fe9fa677357b1e0b3452f0161/dft/reflect/results/arm64/rows.csv).

[Measured source and raw data](https://github.com/gen740/fftw/tree/4dc458a606685f3fe9fa677357b1e0b3452f0161/dft/reflect) · [Recompute Table 6](README.md#reproduce-table-6)

The patch registers Reflect as a solver for the entire transform. We built [upstream FFTW](https://github.com/FFTW/fftw3/tree/a7b679c528330cf6258253d6dcf5ec90552e6c93) and the [patched library](https://github.com/gen740/fftw/tree/4dc458a606685f3fe9fa677357b1e0b3452f0161) with the same FFTW 3.3.11 codelets and compiler flags on each machine. Each run used one thread, aligned interleaved doubles and separate input and output arrays in natural order. We used NEON on the M3 Max and enabled SSE2, AVX and AVX2 on the Core i9. At 1,024 points the AVX2 kernel implements the 21,838 gates with 852 vector additions or subtractions and 4,904 vector FMAs, using two or four lanes. FFTW calls the positive-exponent transform backward. For a forward transform, we store bin $k$ at $(-k)\bmod N$. On both CPUs the maximum relative $\ell_2$ error against a direct DFT was below $2.34\times10^{-15}$ across all real basis vectors and four random inputs per supported size and sign.

Table 6 compares the libraries in the same planning mode. ESTIMATE can stop at a direct solver such as Reflect. The other modes time competing plans. We cleared FFTW's saved decisions before each plan and randomized planning order. Each process reused one plan per build, size, sign and mode for 20 timed pairs after warm-up. We alternated execution order on identical inputs and averaged $2^{20}/N$ calls to `fftw_execute` per timing. We excluded planning time and kept all pairs, including those in which FFTW chose a standard kernel.

**Table 6.** Median paired ratios of stock to patched time, forward / backward. Values above one favor the patch. Parentheses count plans using Reflect across both directions, out of 20 for MEASURE and 6 each for PATIENT and EXHAUSTIVE. ESTIMATE selected Reflect in all 20 plans per row.

| CPU | N | ESTIMATE | MEASURE | PATIENT | EXHAUSTIVE |
|:---|---:|---:|---:|---:|---:|
| M3 Max | 32 | 1.152 / 1.127 | 1.147 / 1.109 (17) | 1.105 / 1.130 (5) | 1.259 / 1.143 (6) |
| M3 Max | 64 | 1.398 / 1.397 | 1.059 / 1.131 (12) | 1.079 / 1.147 (5) | 1.132 / 1.137 (5) |
| M3 Max | 128 | 1.338 / 1.339 | 1.036 / 1.112 (13) | 1.122 / 1.130 (5) | 0.998 / 1.016 (3) |
| M3 Max | 256 | 1.338 / 1.351 | 1.139 / 1.168 (20) | 1.148 / 1.220 (6) | 1.100 / 1.238 (6) |
| M3 Max | 512 | 1.299 / 1.327 | 1.097 / 1.104 (19) | 1.056 / 1.091 (6) | 1.135 / 1.090 (6) |
| M3 Max | 1,024 | 1.265 / 1.281 | 1.072 / 1.068 (20) | 1.061 / 1.055 (6) | 1.059 / 1.070 (5) |
| M3 Max | 2,048 | 1.124 / 1.153 | 1.042 / 1.008 (9) | 0.993 / 0.998 (0) | 0.999 / 0.988 (0) |
| Core i9 | 16 | 1.197 / 1.258 | 1.199 / 1.258 (20) | 1.197 / 1.263 (6) | 1.193 / 1.257 (6) |
| Core i9 | 32 | 1.180 / 1.171 | 1.038 / 1.042 (18) | 1.043 / 1.038 (6) | 1.018 / 1.026 (6) |
| Core i9 | 64 | 1.631 / 1.498 | 0.999 / 1.000 (0) | 1.017 / 1.003 (0) | 0.988 / 1.016 (0) |
| Core i9 | 128 | 1.829 / 1.739 | 1.000 / 1.016 (0) | 0.991 / 1.025 (0) | 1.000 / 1.024 (0) |
| Core i9 | 256 | 1.599 / 1.556 | 0.997 / 1.011 (0) | 0.996 / 1.015 (0) | 0.995 / 1.016 (0) |
| Core i9 | 512 | 1.318 / 1.286 | 1.001 / 0.999 (0) | 1.005 / 0.995 (0) | 0.999 / 0.997 (0) |
| Core i9 | 1,024 | 1.327 / 1.253 | 1.001 / 0.996 (0) | 1.009 / 1.004 (0) | 0.988 / 0.993 (0) |
| Core i9 | 2,048 | 1.072 / 1.023 | 1.005 / 1.004 (0) | 1.003 / 1.003 (0) | 0.992 / 1.006 (0) |

### Effect of planner choice

Pooling all 200 pairs for the 1,024-point forward transform with MEASURE on the M3 Max gives medians of 1.336 and 1.246 µs for stock and patched FFTW. All ten processes favored the patch. On the Core i9, ESTIMATE gave 2.812 µs for stock FFTW and 2.113 µs for the patched library. MEASURE found faster plans in both builds (1.471 and 1.472 µs). On this CPU the timing-based modes selected Reflect only at 16 and 32 points. At 16 points with MEASURE, the patch reduced the forward median from 15.38 to 12.80 ns.

### Controls

At 4,096 and 8,192 points, ESTIMATE and MEASURE always chose standard FFTW plans in both builds. Median paired ratios ranged from 0.984 to 1.012.

</details>

## Earlier codelets and fixed-plan diagnostics

The following experiments used the original patch and a common x86 binary. Use the direct comparisons above to isolate the effect of the AVX2 changes.

[Original codelet diff](https://github.com/gen740/fftw/commit/30da9e939e3ccfc829563f898b6816a046959d84) · [Patch](../codelet16/reflect16.patch) · [Raw data and methods](../codelet16/README.md) · [Automatic plans](../codelet16/auto.csv) · [Counters](../codelet16/counters.csv)

We implemented two radix-16 codelets for FFTW. The direct codelet computes a 16-point DFT using Reflect. The twiddle codelet first applies the twiddle factors, then computes the same DFT. FFTW can combine either codelet with stock kernels. The 21,838-gate count for the full 1,024-point Reflect circuit does not apply to these hybrid plans. The [M3 Max run](../codelet16/m3max/checks.txt) used NEON and interactive QoS without CPU pinning. For x86 we ran the same binaries on two Google Cloud VMs, one with an AMD EPYC 9B45 (Turin), the other with an Intel Xeon 6985P-C (Granite Rapids). Each server transform used one pinned thread, interleaved doubles and a separate output array. We timed execution after warm-up, excluding planning.

### Fixed plans

In Table 7, column T replaces only the stock radix-16 twiddle codelet. Comparing T with column 16 isolates this change. Changing the radix also changes the child transform. At 512 points, radix 4 calls a 128-point kernel and radix 8 a 64-point kernel. We checked the selected plans and verified relative $\ell_2$ errors below $10^{-12}$ against a reference plan. We took the median over 20 rounds for each input and placement, then the median over eight inputs at two relative output offsets (0 and 128 bytes).

**Table 7.** Forward times in ns. Columns 4, 8 and 16 use the indicated stock outer radix. T replaces the radix-16 twiddle codelet. TN also replaces the 16-point leaf, present here only at N = 256. Bold marks the fastest plan in each row.

| CPU | N | 4 | 8 | 16 | T | TN |
|:---|---:|---:|---:|---:|---:|---:|
| Turin | 256 | **166.1** | 172.8 | 178.8 | 169.0 | 174.0 |
| Turin | 512 | 724.6 | 376.4 | 391.0 | **373.4** | — |
| Turin | 1,024 | 1,039.2 | 1,268.7 | 894.2 | **864.8** | — |
| Granite Rapids | 256 | 205.5 | 195.8 | 207.8 | 191.4 | **186.2** |
| Granite Rapids | 512 | 566.3 | 442.4 | 467.9 | **417.8** | — |
| Granite Rapids | 1,024 | 1,381.8 | 1,354.9 | 1,078.2 | **1,029.5** | — |

### Codelet choice and decomposition

T was faster than stock radix 16 in all six cases. At 4,096 points on Turin, replacing the middle stage of $8\times16\times32$ reduced the median from 6,123 to 5,985 ns. The stock $2\times32\times64$ plan was still faster at 5,767 ns. On Granite Rapids the same replacement reduced the median from 7,298 to 6,961 ns, below the 7,833 ns for $2\times32\times64$.

### Automatic planning

Ten processes each planned anew and timed 20 pairs in alternating order. We took the median paired saving in each process, then the median across processes. At 1,024 points, MEASURE selected Reflect in 10 of 10 forward plans on Turin and 9 of 10 on Granite Rapids. Registering both codelets saved 3.36% and 4.92% relative to stock FFTW, respectively. At 256 points the selection counts were 1 and 10, with savings of -0.40% and 3.14%. In a separate 256-point ESTIMATE comparison, removing the direct Reflect codelet increased times by 9.40% and 12.71%.

On the M3 Max at 1,024 points, MEASURE selected a Reflect codelet in nine of ten forward plans. Seven processes favored the patch. The median paired reduction was 0.28%, with process medians from −1.25% to 1.23%. At 256 and 512 points the reductions were 1.31% and −2.20%, respectively. At 4,096 points no forward plan used Reflect, so the 0.87% difference cannot be attributed to execution of the codelet.

### Hardware counters

We compared two versions of the Reflect twiddle codelet on Granite Rapids with the same $16\times32$ plan. The version with access to more vector registers reduced cycles per FFT from 1,798 to 1,622, dispatches to ports 2, 3 and 10 combined from 1,960 to 1,477, and retired loads missing L1 from 2.02 to 0.14. Retired integer shuffles stayed at 504. These medians of three runs per event suggest less load pressure but cannot establish port saturation or a cache bottleneck. The Turin VM exposed no usable counters. Separate [instrumentation](../codelet16/README.md) at 1,024 points counted more shuffle and permutation instructions for T than for stock radix 16 (1,560 versus 1,464), even though T was faster.
