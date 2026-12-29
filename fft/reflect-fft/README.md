# Reflect FFT

For a power-of-two complex FFT, [Bridge](BRIDGE.md) and [Reflect](reflect/README.md) use $(7/3)N\log_2 N+O(N)$ real operations when each fused multiply-add (FMA) counts as one. The [Linzer–Feig construction](https://doi.org/10.1090/S0025-5718-1993-1159169-0) has leading coefficient $8/3$ under the same convention.

Reflect pairs two real transforms and shares intermediate values across rotations. It keeps Bridge’s $7/3$ coefficient and reduces the linear term. At **1,024 points**, Reflect saves **402 operations** over Bridge (21,838 vs. 22,240).

[**Paper (PDF)**](paper/main.pdf) · [FFTW benchmarks](paper/RESULTS.md) · [Short NumPy example](dft_numpy.py) · [Count operations](dft.py) · [Lean proof](lean/fma/README.md#reflect) · [Prior work](bridge/PRIOR-ART.md)

## Try Reflect

[dft_numpy.py](dft_numpy.py) is a **short NumPy version of Reflect**. Run it with `python3 dft_numpy.py`. [The rotation in §4.2](dft_numpy.py#L36-L50) uses the same intermediate `d` for both differences. This example applies the scales explicitly and checks all 1,024 outputs against `n * np.fft.ifft(x)` for the positive-exponent convention.

[dft.py](dft.py) counts real operations for the same 1,024-point transform with [split radix](dft.py#L12) and [Reflect](dft.py#L48). Keep [utility.py](utility.py) beside it and run with Python 3.13+. No external packages are required.

```console
$ python3 dft.py
fft: 25,488 real operations
fft_reflect: 21,838 real operations
saved: 3,650 operations (14.3%)
Max absolute error = 1.550e-13
fft == fft_reflect (absolute error < 1e-10): True (1024/1024)
```

Start with [the frequency groups](dft.py#L82) and [the five FMAs](dft.py#L106-L110). Each even child passes the operands of a butterfly to its parent. The parent computes only one side of each butterfly and shares the remaining work. The odd rotations use the reciprocal form of §4.2.

[utility.py](utility.py) counts each call to `add`, `sub` and `fma`. The `Scalar` type rejects direct arithmetic on samples. The count excludes coefficient setup, sign changes, swaps and integer index calculations such as `n // 4`. The recursion matches the [paper’s count](reflect/README.md#one-recurrence) from 16 points onward. Smaller top-level transforms use split radix.

## One shared value saves one operation

In this block of the 64-point FFT, two rotations feed two sums. Sharing **D** removes one operation. The next stage absorbs the scale on **B**.

![Before, six operations form B and A. Reflect uses five FMAs to form tB and A.](assets/reflect64.svg)

Here $c=1+t^2$. Squares are inputs. Each circle costs one operation. [Trace wires 714–722 in the generated C++](reflect/README.md#trace-the-64-point-graph).

## Complex FFT counts

For $N=2^m$ the output is $X_k=\sum_{j=0}^{N-1} x_j e^{2\pi i jk/N}$, unnormalized and in natural order. A signed real addition, subtraction, multiplication or FMA costs one. Only constants independent of the input are precomputed. All input-dependent corrections and final output scales are included. Reflect uses the default `short` policy.

| N | **Reflect** | Bridge | Linzer–Feig |
|---:|---:|---:|---:|
| 64 | **774** | 796 | 912 |
| 256 | **4,270** | 4,368 | 5,008 |
| 1,024 | **21,838** | 22,240 | 25,488 |
| 4,096 | **106,446** | 108,064 | 123,792 |
| 8,192 | **232,000** | 235,237 | 269,428 |
| 65,536 | **2,314,702** | 2,340,640 | 2,679,696 |

When an FMA counts twice, Reflect uses **40,438 FLOPs** at 1,024 points (3,238 adds or subtracts and 18,600 FMAs). That is 220 more FLOPs than Bridge. [Reflect counts](reflect/reference.csv) · [Baseline counts](bridge/results/counts.csv)

## Reflect inside FFTW

We [patched FFTW 3.3.11](https://github.com/FFTW/fftw3/compare/master...gen740:fftw:reflect16) to add Reflect radix-16 codelets for NEON and AVX2. The standard FFTW planner can combine these codelets with stock kernels. At 1,024 points, it selected a Reflect codelet in all ten forward `MEASURE` plans on each of the three CPUs.

* [Compare stock and patched FFTW](paper/RESULTS.md) for Apple M3 Max, AMD Turin and Intel Granite Rapids.
* [Reproduce the timings](codelet16/README.md#tuned-codelets) with the exact patches for [AArch64](codelet16/neon-fcma/reflect16.patch) and [x86-64](codelet16/native-x86/wr.patch).
* [Compare standalone kernels](reflect/neon/README.md) on Apple Silicon or [check other lengths](reflect/neon/sizes/README.md).

## Reflect schedule and verification

For every $N=2^m$ with $m\ge3$, [Lean proves](lean/fma/Indexed.lean) that one finite program computes both coordinates of every DFT bin with the following exact gate count.

```math
T_m=\left(\frac73m-\frac{145}{72}\right)N+7-\frac{(-1)^m}{9}.
```

The [proof](lean/fma/README.md#reflect) constructs the circuit over compatible unit roots. Lean derives its rotation coefficients and verifies all output coordinates. The [Python generator](reflect/README.md#one-recurrence) is checked separately at finite sizes. For smaller coefficients at small angles, try `--policy guard`.

Run the circuit tests and compare the generated graphs with the Lean schedule at powers of two from 4 through 16,384. The second command requires Lean 4.35.0.

```sh
python3 -B -m unittest reflect.test_reflect
python3 -B lean/fma/check.py --reflect-audit
```

For an independent check of all 4,194,304 real matrix coefficients of the 1,024-point `short` program, run `python3 -B -m reflect 1024 --matrix`. This checks the ideal coefficients before floating-point rounding and can use substantial memory.

**Floating-point accuracy.** For one seeded complex input per length, `short` in binary64 had relative L2 error $7.35\times10^{-16}$ at 1,024 points and $3.34\times10^{-15}$ at 65,536 points. The [test](reflect/check_accuracy.py) compares all outputs against a separate radix-2 FFT using 50-digit decimal arithmetic. These [sample errors](reflect/accuracy.csv) give no worst-case bound. Reproduce with `python3 -B reflect/check_accuracy.py`.

## Further reading

[Paper by section and build instructions](paper/README.md) · [Bridge construction](BRIDGE.md) · [Arbitrary lengths](paper/README.md#arbitrary-lengths) · [FFT overview](../README.md)

> [!NOTE]
> **AI contribution**
>
> The final circuit was selected by a custom search algorithm developed by gen740, without any LLM in the search loop. OpenAI Codex assisted with the search space, candidate implementations, Lean proofs and manuscript. Astra provided implementation support.
