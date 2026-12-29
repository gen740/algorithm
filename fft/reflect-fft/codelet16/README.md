# Radix-16 Reflect kernels in FFTW

[Section 7 results](../paper/RESULTS.md) · [Recompute from CSV](../paper/README.md#radix-16-codelets) · [Reflect overview](../README.md)

## Tuned codelets

Each patch adds radix-16 kernels to FFTW 3.3.11. Use the patch for your architecture against [FFTW a7b679c5](https://github.com/FFTW/fftw3/commit/a7b679c528330cf6258253d6dcf5ec90552e6c93). The standard planner chooses which kernels to use.

| CPU | Patch | Experiment | Raw times | Selected plans |
|---|---|---|---|---|
| Apple M3 Max | [NEON](neon-fcma/reflect16.patch) | [Build and test](neon-fcma/README.md) | [CSV](neon-fcma/original/auto/regss/rows.csv) | [CSV](neon-fcma/original/auto/regss/plans.csv) |
| AMD Turin | [AVX2](native-x86/wr.patch) | [Native build](native-x86/README.md) | [CSV](native-x86/turin/results/stock/wr/rows.csv) | [CSV](native-x86/turin/results/stock/wr/plans.csv) |
| Intel Granite Rapids | [AVX2](native-x86/wr.patch) | [Native build](native-x86/README.md) | [CSV](native-x86/granite/results/stock/wr/rows.csv) | [CSV](native-x86/granite/results/stock/wr/plans.csv) |

The [full solver](../paper/RESULTS.md#full-fftw-solver) runs the complete Reflect circuit. It has a [separate implementation](https://github.com/gen740/fftw/tree/4dc458a606685f3fe9fa677357b1e0b3452f0161/dft/reflect).

## Original codelets

<details>
<summary>Earlier patch, fixed plans and hardware counters (Table 7)</summary>


[Supplementary Table 7](../paper/RESULTS.md#fixed-plans) · [Patch](reflect16.patch) · [Twiddle-only registration](only.patch) · [Timing harness](source/bench)

From the `fft/reflect-fft` directory with Python 3.11+ and assertions enabled, run

```sh
python3 -B codelet16/analyze.py
python3 -B paper/main_tables.py
```

The first script checks plan labels, paired timing rounds and numerical errors. The second checks [Table 7](../paper/RESULTS.md#fixed-plans) against `fixed.csv`. The [Turin](turin/) and [Granite Rapids](granite/) directories contain the original CSV files, including plan strings and failed counter reads. Sign −1 denotes forward and +1 unnormalized backward. Times are nanoseconds per out-of-place transform. Planning time appears separately in the automatic plan logs.

## What each comparison holds fixed

* [Fixed plans](fixed.csv) and [paired effects](effects.csv). The [diagnostic hook](source/fixed.c) requests specific plans. Read the printed tree for the child kernels. At 1,024 points the outer radix 4 entry is 4 × 4 × 64. T replaces the twiddle codelet, which applies the twiddle factors and computes a 16-point DFT. TN also replaces the direct 16-point leaf. At 4,096 points only the forward direction was tested. Each of eight input seeds uses both 0 and 128 byte relative output offsets. Take a median over 20 rounds and then across those 16 cases. Placements sharing an input are related.
* [Planner](auto.csv). Each of ten new processes replans with cleared wisdom, warms up for 128 calls and alternates the order of 20 timed pairs after discarding the first pair. Each batch has 2^20/N calls. The stock comparison registers both Reflect kernels in auto/regss and only the twiddle in auto/only. The direct/only comparison starts with both and removes the direct registrations. A positive saved_pct is a reduction in execution time. It is the median of within-process median paired savings, so its sign can differ from the change in separately aggregated medians. All planner decisions count, even when Reflect was skipped.
* [Hardware counters](counters.csv). The [old](source/old.c) and [revised](source/reflect16.c) variants both use Reflect for T. Each user-space event was measured separately three times at offset zero over 2^21/N calls. Counts scale by enabled/running time. Failed or unscheduled reads are excluded. Turin had no usable PMU. Granite Rapids port groups count dispatches. L1miss counts retired loads missing L1. The zero L2 counts give no useful discrimination. See the raw event encodings in fixed.c.
* [Shuffle instrumentation](source/instrument.py) counts executed shuffle, permutation, unpack, blend, insert, extract and duplicate instructions in selected codelets. It runs separately from timings and includes floating-point operations outside the integer shuffle event. The probe checks that a second execution doubles the count.

## Original build settings

### Apple M3 Max

The [NEON run](m3max/checks.txt) compares stock FFTW with the [same radix-16 patch](https://github.com/gen740/fftw/commit/30da9e939e3ccfc829563f898b6816a046959d84) used on x86. Apple Clang 21.0.0 compiled both libraries with `-O3 -mcpu=native -ffp-contract=fast`. The single benchmark thread requested interactive QoS. macOS chose the core. We repeated the automatic stock vs. both-codelet comparison with the same ten seeds, lengths, directions and planning modes as the servers. [Paired times](m3max/auto/regss/rows.csv) · [Selected plans](m3max/auto/regss/plans.csv)

From this directory, with Autoconf, Automake, GNU Libtool and the Apple command line tools available, set `release` and `repo` to the FFTW 3.3.11 tarball and a local FFTW checkout containing the base commit. Use a new build directory.

```sh
src="$PWD/source"
bash "$src/build.sh" "$release" "$repo" build-m3
(cd build-m3 && bash "$src/run-m3.sh" results)
```

### x86-64

One Google Cloud VM per processor, each with two vCPUs. The AMD EPYC 9B45 reported family 26 model 2 stepping 1 and the Intel Xeon 6985P-C family 6 model 173 stepping 1. Both ran the same Linux x86-64 binaries on CPU 0 with one thread, preserved input and interleaved binary64 data. Clang 21.1.8 used `-O3 -march=native -ffp-contract=fast` on the build host. The AVX2 twiddle can use AVX-512F/VL with 256-bit vectors.

[build.sh](source/build.sh) overlays FFTW commit `a7b679c528330cf6258253d6dcf5ec90552e6c93` on the checked 3.3.11 release and applies reflect16.patch to the candidate. [build-variants.sh](source/build-variants.sh) takes absolute paths to a disposable configured candidate tree and a separate output directory. It overwrites objects for the instrumentation pass. Use old.c as the common reflect16.c in a separate candidate copy for the old counter baseline. The archived guest driver records the execution order and expects staged libraries, a loader, a checksum manifest and compiled drivers. Those machine-specific files are omitted. Recomputing the tables needs only the CSV files and Python.

</details>

See [COPYING](COPYING) and [BENCH-LICENSE](BENCH-LICENSE) for the code and harness licensing.
