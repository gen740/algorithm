# CPU comparisons using shared matrix products

[Home](../README.md) · [Separate nested differentiation study](../automatic-differentiation/hyper-dual/measurements.md)

Full cubic multiplication drops from 38.877 to 24.232 ms at size 768 but rises from 1.576 to 1.661 at 256. Shared squares favor nine over eight products at all three sizes. Compare matched outputs and scalar types.

## Protocol

28 December 2026, macOS 27.3 arm64, Python 3.13.18, NumPy 2.5.5, JAX/jaxlib 0.12.2. Contiguous random squares in float64 via [Accelerate](../automatic-differentiation/hyper-dual/kernel.py) or complex128 via NumPy, one matrix per tap or position. Median elapsed ms over three inputs with three shuffled rounds each. Warmup error is the largest per-component maximum absolute difference divided by the first method's corresponding maximum magnitude. The reference also rounds. Shared host, nine dependent trials. [CPU](cpu.csv) · [Simultaneous](shared.csv) · [JAX](jet.csv)

| Task | Methods | 256 | 512 | 768 |
|---|---|---:|---:|---:|
| [Cubic](../matrix-multiplication/cubic-polynomial/) | 16 / 7 | 1.576 / 1.661 | 13.559 / 9.515 | 38.877 / 24.232 |
| Orders 0–3 | 10 / 7 | 0.959 / 1.435 | 8.151 / 8.431 | 24.589 / 22.556 |
| JAX variant JAX JIT | jet / 7 | 1.132 / 1.240 | — | 22.196 / 18.114 |
| [Multicomplex](../matrix-multiplication/multicomplex/) | real 27 / real 12 / complex 4 | 14.233 / 5.855 / 4.643 | 33.503 / 20.885 / 21.353 | 88.905 / 54.052 / 60.717 |
| [Affine](../automatic-differentiation/affine-hyper-dual/) | 7 / 5 | 0.700 / 0.761 | 6.359 / 5.440 | 16.916 / 13.956 |
| [Triple](../automatic-differentiation/triple-dual/) | 27 / 21 / 16 | 2.832 / 3.094 / 2.960 | 24.634 / 21.372 / 19.225 | 68.521 / 58.839 / 50.370 |
| [Filter](../convolution/four-tap/) | 16 / 7 | 1.663 / 1.754 | 14.082 / 9.756 | 40.796 / 25.670 |
| Filter and mixed terms | 112 / 49 / 35 | 11.957 / 8.645 / 8.874 | 100.356 / 53.490 / 49.561 | 284.548 / 144.548 / 127.781 |
| [Three square parameters](../bilinear-complexity/shared-square/) | 17 / 9 / 8 | 2.956 / 1.535 / 2.087 | 17.398 / 9.300 / 10.895 | 50.619 / 26.779 / 30.534 |

- Packed and grouped filters at 768 took 53.117 and 49.454 ms with strided outputs allowed. Differentiated packed112 and packed80 took 362.399 and 274.283. Product counts use original-size equivalents. Packing was exploratory.
- The 35-product plan beat 49 in 2/9, 8/9 and 8/9 rounds. The full gain includes filtering.
- Separate square parameters use two complex triples for −1, scaled seven for zero and four for one. Eight and nine omit input scaling and reconstruct every output.
- JAX uses CPU float64 without factorial factors and synchronizes after preplacement and compilation. HLO shows ten and seven dots. Unlogged pilots at 768 favored jet 35.992 over 38.688 and four complex over twelve real. These are outside the CSV.
- Timings include per-call linear maps and reconstruction, excluding generation, table expansion and compilation. Actual thread counts were unconfirmed.

## Replay

Use these scripts with their own aligned buffers. Summaries and counterexamples require only the standard library.

```sh
python3 -E -B -S summary.py
python3 -E -B -S cancellation.py
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B measure.py > replicate-cpu.csv
python3 -B shared.py > replicate-shared.csv
JAX_PLATFORMS=cpu python3 -B jet_cpu.py > replicate-jet.csv
```

All ordinary logged errors were below $2\cdot10^{-14}$. For [the tiny example](cancellation.py) with inputs $(1,2^{-70},0,0)$ and $(1,0,0,0)$ the true slope is $2^{-70}$. Binary64 cubic interpolation returns about $-5.90\cdot10^{-17}$ and both shared-square plans return zero.
