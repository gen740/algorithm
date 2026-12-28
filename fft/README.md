# FFT circuits and arithmetic counts

[All subjects](../README.md) · [Reflect](reflect-fft/README.md) · [Bridge](reflect-fft/BRIDGE.md) · [Paper](reflect-fft/paper/main.pdf) · [Prior work](reflect-fft/bridge/PRIOR-ART.md)

## Choose the arithmetic model

Both implementations compute an unnormalized complex DFT. Their objectives differ, so each row uses its own counting rule.

| Implementation | Cost of one FMA | Complex N = 1,024 | Exponent sign |
|---|---:|---:|---|
| [Reflect](reflect-fft/README.md) | 1 | 21,838 | positive |
| [FLOP-optimized FFT](flops/README.md) | 2 | 33,032 | negative |

[Why the FLOP count improves on faster-fft](flops/README.md#why-the-count-drops) compares four policies and traces a 64-point example. Reversing the nonzero frequency bins converts between signs with free routing.

## Unit-cost FMA circuits

At 1,024 points **Reflect uses 21,838 operations for complex input and 10,406 for real input**. The [exact checker](reflect-fft/check.py) regenerates both circuits and their Diamond predecessors and compares every coefficient with the DFT.

| Circuit at N = 1,024 | Add/subtract | FMA | Total | Real coefficients checked |
|---|---:|---:|---:|---:|
| [Diamond](partial-walsh/README.md), complex | 4,062 | 19,058 | 23,120 | 4,194,304 |
| [Reflect](reflect-fft/reflect/README.md), complex | 3,238 | 18,600 | **21,838** | 4,194,304 |
| [Scaled Reflect](scaled-reflect/README.md), complex | 4,558 | 17,280 | **21,838** | 4,194,304 |
| Diamond, real | 1,636 | 9,190 | 10,826 | 1,050,624 |
| Reflect, real | 1,488 | 8,918 | **10,406** | 1,050,624 |

We use the unnormalized positive-exponent DFT in natural order. Real inputs return bins 0 through 512, including both endpoints. Each signed real addition, subtraction, multiplication or FMA costs one. Only input-independent constants are prepared in advance. With an FMA counted twice, complex Reflect costs 40,438 FLOPs, 220 more than [Bridge](reflect-fft/BRIDGE.md).

[Scaled Reflect](scaled-reflect/README.md) lowers the two-cost count to 39,118 FLOPs at the same depth. Its separate deletion check shows why further unit-cost savings require new intermediate directions in the binary linear model.

## Two complementary checks

**Generated programs.** The checker reads the emitted instructions, counts the gates and checks the two CSV tables. Real Diamond uses the original ABFMA format. Its C, F and Y instructions are a subset of version 3, so only the header changes. The [independent matrix checker](reflect-fft/reflect/matrix.py) uses integer arithmetic in the cyclotomic representation with $z^{512}=-1$. A coefficient bound makes the packed comparison exact. Equality on all real basis inputs proves equality for every input by linearity. This covers the four Diamond and Reflect programs before rounding. [Scaled Reflect](scaled-reflect/rescale.py) uses the same matrix checker in a separate run.

**All powers of two.** For the complex transform, [indexedDFT](reflect-fft/lean/fma/Indexed.lean) gives a finite circuit, valid addresses for every output and the exact operation count under the [scalar and root assumptions](reflect-fft/lean/fma/README.md#scalar-and-root-assumptions). For $N=2^m$ with $m\ge3$,

$$
72T_m=(168m-145)2^m+504-8(-1)^m.
$$

The leading coefficient is $7/3$, compared with $8/3$ for [Linzer–Feig](https://doi.org/10.1090/S0025-5718-1993-1159169-0). The Lean theorem constructs a circuit. The Python generator is checked separately at the stated size. Neither result proves optimality or a runtime advantage.

## Reproduce

From the algorithm repository root, use Python 3.13+ and Lean 4.35.0. The full matrix checks can take several minutes and substantial memory.

```sh
python3 -E -B -S fft/reflect-fft/check.py
cd fft/reflect-fft
python3 -B lean/fma/check.py
python3 -B -m unittest reflect.test_reflect
```

The [implementation](reflect-fft/reflect/README.md) includes C++ emission, a [64-point wiring example](reflect-fft/reflect/README.md#trace-the-64-point-graph), [accuracy samples](reflect-fft/reflect/accuracy.csv) and [CPU measurements](reflect-fft/reflect/neon/README.md). The [arbitrary-length proof](reflect-fft/lean/README.md) uses a separate cost model.

The [upstream snapshot](https://github.com/gen740/fft/tree/a5706fe9da45fa083807403189e8ec266ca56374) retains its [MIT notice](reflect-fft/LICENSE). Here we added the cross-check above and translated the arbitrary-length benchmark guide. Run commands in the imported documentation from `fft/reflect-fft/` unless stated otherwise.
