# Native x86-64 Reflect16 experiment

[All measured patches](../README.md) · [Section 7 results](../../paper/RESULTS.md) · [Recompute the timings](../../paper/README.md#radix-16-codelets)

[Summary](summary.csv) · [Recompute](analyze.py) · [Build driver](source/build.py) · [Trial order](source/run.py)

The two 2-vCPU guests used the same generated FFTW sources, Clang 21.1.8 and libraries. Each built the FFTW objects and timing harnesses locally with `-O3 -march=native -ffp-contract=fast`. We reused the configured Linux source tree and codelet lists from the earlier FFTW 3.3.11 experiment (upstream a7b679c5, SSE2, AVX and AVX2). FFTW's separate AVX-512 codelet family was disabled. The compiler could use instructions available on each guest, including AVX-512VL. Common objects were linked unchanged into each variant on the same host.

## Selection and confirmation

* Each comparison used one thread on CPU 0, interleaved doubles and preserved input. Both FFT signs, ESTIMATE and MEASURE, and 256, 512, 1024 and 4096 points were included. Time excludes planning. Each process made fresh plans. Each timed batch executed 2^20/N transforms after 128 warm-up calls.
* Pilot runs compared each version against stock with four seeds. Each guest selected the new candidate with the highest unweighted mean of the four forward MEASURE savings. The selection excluded the previous version. The winner can therefore be slower than the previous version.
* Ten different seeds then compared that candidate with stock FFTW (stock) and the previous codelet (direct). Direct here refers to a head-to-head timing, not to a forced FFT decomposition. The FFTW planner was free to skip Reflect. The stock and direct measurements are independent.
* Positive saving means less time. The summary takes medians of 20 alternating paired savings within each process, then the median over processes. Displayed times are aggregated separately. Wins count processes with a positive median saving. Selected counts plans that actually used Reflect.

Run `python3 analyze.py` from this directory to validate the CSVs and reproduce the summary. The source directory records the build inputs and diagnostic scripts. Run `python3 gen.py` inside source to generate candidates from prev.c. The timing sources are [bench.cpp](../source/bench.cpp) and [paired-revision.cpp](../source/paired-revision.cpp). The offline toolchain and generated FFTW source tree are not included here.

| Variant | Change |
|---|---|
| prev | Previous AVX2 implementation with expanded twiddles |
| compact | Store a single cosine and sine per factor with FFTW t1 |
| rot | Use signed fused multiply-add for rotations by ±i |
| wide | Specialize the row stride of 128 doubles |
| wr | Combine wide and rot |
| combo | Combine compact, rot and wide |

## Results

The [two-file patch](wr.patch) keeps the expanded AVX2 twiddles. Both CPUs selected wr among the new candidates. Full compilation and tests took 117.66 seconds on AMD EPYC 9B45 (znver5) and 141.71 seconds on Intel Xeon 6985P-C (graniterapids). The stock link completed after 102.69 and 127.71 seconds. These intervals exclude VM startup, transfer and timing runs. Both hosts used 2 vCPUs. The [Turin log](turin/build-and-run.log) and [Granite Rapids log](granite/build-and-run.log) include both AVX2 widths. A driver launch failed before the first timing pair. We corrected relative executable and library paths and started all trials from scratch using the same binaries.

Forward MEASURE. The stock and wr times (µs) are from the stock comparison. The last column uses separate paired runs against prev, the previous AVX2 codelet.

| CPU | N | Stock | wr | Saving vs stock | Reflect plans | Saving vs prev |
|---|---:|---:|---:|---:|---:|---:|
| Turin | 256 | 0.164 | 0.165 | 0.10% | 1/10 | 0.44% |
| Turin | 512 | 0.368 | 0.366 | 0.35% | 3/10 | 0.21% |
| Turin | 1,024 | 0.838 | 0.822 | 1.83% | 10/10 | 0.64% |
| Turin | 4,096 | 5.432 | 5.211 | 3.69% | 9/10 | 0.80% |
| Granite Rapids | 256 | 0.200 | 0.189 | 7.25% | 10/10 | 2.44% |
| Granite Rapids | 512 | 0.448 | 0.417 | 6.38% | 10/10 | 1.59% |
| Granite Rapids | 1,024 | 1.062 | 0.989 | 3.50% | 10/10 | 1.77% |
| Granite Rapids | 4,096 | 7.213 | 7.005 | 1.88% | 10/10 | −0.50% |

In the direct 1,024-point comparisons wr won 8/10 processes on Turin and 10/10 on Granite Rapids. Selection varied at smaller sizes. On Turin the 256-point direct comparison never selected wr. Forward ESTIMATE on Turin regressed against prev by 1.29% at 512 and 0.85% at 1,024. The pilot at 1,024 showed little benefit from compact twiddles on either CPU. Assembly CSVs count instructions across whole compiled functions, including mutually exclusive stride paths. They are not dynamic instruction counts.

The source folder includes the corrected timing driver. The input checksums refer to the original offline bundles before the path correction. The driver and the two generated codelet lists use the same paths as the experiment after staging the tools and source tree. The raw and timing files do not contain the temporary SSH keys or VM metadata.
