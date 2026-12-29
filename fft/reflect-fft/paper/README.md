# Bridge and Reflect

[**A Complex FFT with Leading Coefficient 7/3 under Unit-Cost Fused Multiply-Add**](main.pdf)

gen740 · 14 pages · [LaTeX](main.tex) · [Build the PDF](#build-the-main-paper) · [Reflect overview](../README.md)

[Section 7 timings](RESULTS.md) · [Measured FFTW patches](../codelet16/README.md) · [Recompute the results](#radix-16-codelets)

| Pages | Sections | Contents |
|---|---|---|
| 1 | 1. Introduction | Unit-cost FMA and the leading and linear coefficients |
| 2 | 2. Fast Fourier Transform | Radix-2 butterflies, the split-radix decomposition and their operation counts |
| 3–5 | 3. Bridge | Shared sums and rotations, and exact operation counts (Theorem 1, p. 5) |
| 6–7 | 4. Reflect | Paired real transforms, a [64-point example](../reflect/README.md#trace-the-64-point-graph) and the exact count (Theorem 2, p. 7) |
| 8 | 5. Arbitrary lengths | Good–Thomas for both circuits, the mixed Bridge recurrence and Bluestein for large odd factors |
| 9 | 6. Formal verification | [Lean proof scope](../lean/fma/README.md) and assumptions |
| 10 | [7. Results and 8. Discussion](main.pdf#page=10) | Operation counts and 1,024-point FFTW MEASURE timings with the [full solver](https://github.com/gen740/fftw/tree/reflect) and the separate [tuned codelets](RESULTS.md#radix-16-codelets) |
| 11 | Reproducibility | Verification commands, acknowledgments and references |
| 12 | [Appendix A](main.pdf#page=12) | Refined Bridge at the π/4 rotation and the derivation of its exact count |
| 13 | [Appendix B](main.pdf#page=13) | A 16-point example of elementary Bridge and its gate count |
| 14 | [Appendix C](main.pdf#page=14) | Reflect merge gate counts and initial values |

## Build the main paper

Run the commands on this page from [fft/reflect-fft](../). Use Python 3.13+ and a recent TeX Live with pdfLaTeX, newtx, microtype, TikZ and the standard AMS packages. The generated files are included. To compile without regenerating tables, skip the Python step. Run each command block from the same starting directory.

```sh
python3 -B paper/main_tables.py
cd paper
pdflatex -halt-on-error main.tex
pdflatex -halt-on-error main.tex
```

The generator writes the mixed-length table to [main-data.tex](main-data.tex) and checks supplementary Tables 3–7 against the archived data. At 1,024 points, the [M3 Max comparison](../reflect/neon/README.md) times Reflect, Bridge, tiled kernels and four FFTW modes in matched rounds. Run the [benchmark](../reflect/neon/README.md#reproduce-the-comparison) to repeat it. The [earlier M3 Max results](../bridge/native/any/fixed_modes/summary.csv) supply the 65,536-point timings. The [paired NEON experiment](../bridge/native/batch/README.md) reports throughput for two simultaneous transforms.

### Radix-16 codelets

Run these commands from `fft/reflect-fft/` to recompute the three radix-16 rows in Section 7 from the archived trials.

```sh
python3 -B codelet16/neon-fcma/summary.py
python3 -B codelet16/native-x86/analyze.py
```

In the [Apple summary](../codelet16/neon-fcma/summary.csv), select `trial=original`. In the [x86 summary](../codelet16/native-x86/summary.csv), select `phase=stock` and `candidate=wr`. In both files use `n=1024`, `sign=-1` and `mode=measure`. Divide times in ns by 1,000 for µs. The [experiment directory](../codelet16/README.md) links each CPU to its patch, raw times and selected plans.

For [Table 7](RESULTS.md#fixed-plans), follow the [original fixed-plan checks](../codelet16/README.md#original-codelets).

### Reproduce Table 6

Table 6 compares stock and patched FFTW in the same planning mode. The table generator checks the [arm64](fftw/arm64.csv) and [x86-64](fftw/x86_64.csv) summaries, including the number of pairs, planner selections and control sizes. The [FFTW fork at the measured revision](https://github.com/gen740/fftw/tree/4dc458a606685f3fe9fa677357b1e0b3452f0161/dft/reflect) contains the source, compiler options, raw timings, plans, instruction counts and numerical checks. The test runs one out-of-place complex transform per call with interleaved doubles and one execution thread. Each process makes one plan per build, sign, size and mode. Its 20 pairs share that decision.

To reproduce the table from the archived raw data, run these commands from `fft/reflect-fft/`. Use the [native build instructions](https://github.com/gen740/fftw/tree/4dc458a606685f3fe9fa677357b1e0b3452f0161/dft/reflect#reproduce) for a new timing run.

~~~sh
git clone -b reflect https://github.com/gen740/fftw.git ../fftw
git -C ../fftw switch --detach 4dc458a606685f3fe9fa677357b1e0b3452f0161
for arch in arm64 x86_64; do
    python3 -B ../fftw/dft/reflect/summarize.py ../fftw/dft/reflect/results/$arch
    cmp ../fftw/dft/reflect/results/$arch/summary.csv paper/fftw/$arch.csv
done
python3 -B paper/main_tables.py
~~~

## Arbitrary lengths

For fixed odd $d$, both kernels retain the leading coefficient $7/3$ at lengths $d2^m$. With unrestricted $d$ the bound is $O(N\log N)$. The [convolution check](check_lengths.py) uses Bluestein for each odd factor above one. It compares Bridge and Reflect against direct summation on the same 72 seeded inputs, including the prime length 1,009. Bridge uses archived dyadic circuits through 65,536 points.

Table 2 uses radix-three and radix-five leaves. The [experiment](../bridge/appendix/experiment.py) checks each real basis input in floating point and every matrix entry in two prime fields. Run from `fft/reflect-fft/` with Python assertions enabled and clang++ with C++20 support.

```sh
python3 -B paper/check_lengths.py
python3 -B bridge/appendix/experiment.py --out paper/mixed.csv \
  --modes split deep pfa_old pfa_new pfa_reflect -- 40 1000 1536
python3 -B paper/main_tables.py
```

The last two commands regenerate [the mixed-length data](mixed.csv) and [the tables](main-data.tex). The [Reflect theorem](../lean/fma/Indexed.lean) covers powers of two. Section 5 gives a mathematical proof for arbitrary lengths. The separate [all-length Lean proof](../lean/README.md) concerns a different construction and cost model.

## Proofs and verification

* [Reflect](../lean/fma/README.md) covers the Lean theorems and the generated circuit checks.
* [Bridge](../bridge/README.md) documents the exact matrix checks, [base cases](../bridge/BASE-PROOF.md) and [finite refinement](../bridge/PROOF.md).
* [Bridge benchmarks](../bridge/native/any/REPRODUCE.md) describe the archived schedules and their numerical checks.
