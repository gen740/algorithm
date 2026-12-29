# FFT circuits and arithmetic counts

[All subjects](../README.md) · [Paper (PDF)](reflect-fft/paper/main.pdf) · [FFTW benchmarks](reflect-fft/paper/RESULTS.md) · [Measured patches](reflect-fft/codelet16/README.md)

For the construction, start with the [Reflect diagram](reflect-fft/README.md#one-shared-value-saves-one-operation) or [Bridge butterflies](reflect-fft/BRIDGE.md#bridge-computation-graph). [Read dft.py](reflect-fft/dft.py) to compare split-radix FFT and Reflect. [utility.py](reflect-fft/utility.py) counts the operations.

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

## Verification

The [matrix checker](reflect-fft/reflect/matrix.py) verifies the generated 1,024-point circuits before rounding. The [Lean theorem](reflect-fft/lean/fma/README.md#reflect) proves correctness and the exact count for the abstract complex Reflect circuit at powers of two from eight onward. See the [proof assumptions](reflect-fft/lean/fma/README.md#scalar-and-root-assumptions) and [numerical tests](reflect-fft/paper/RESULTS.md#numerical-comparisons).

## Reproduce

From the algorithm repository root, use Python 3.13+ and Lean 4.35.0. The full matrix checks can take several minutes and substantial memory.

```sh
python3 -E -B -S fft/reflect-fft/check.py
cd fft/reflect-fft
python3 -B lean/fma/check.py
python3 -B -m unittest reflect.test_reflect
```

The [upstream snapshot](https://github.com/gen740/fft/tree/a5706fe9da45fa083807403189e8ec266ca56374) retains its [MIT notice](reflect-fft/LICENSE).
