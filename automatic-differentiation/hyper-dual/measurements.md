# CPU measurements for nested forward differentiation

28 December 2026. macOS 27.3 arm64, Python 3.13.18, NumPy 2.5.5, JAX/jaxlib 0.12.2, PyTorch 2.16.0 and HIPS Autograd 1.9.1. CPU float64, eight nonzero input matrices. Affine problems need a separate zero-aware baseline.

## Elapsed time in ms

Medians of five trials on each of three inputs. Reject if any output in either row half has maximum absolute difference above $10^{-10}$ times that region's maximum absolute reference value. Timings remain in the logs. The nine-product reference rounds, so see [exact small cases](stability.md).

| Side and input | JAX JIT | PyTorch | Autograd | Same BLAS nine | Seven | Adaptive |
|---|---:|---:|---:|---:|---:|---:|
| 128 normal | 1.326 | 0.735 | 0.420 | **0.201** | 0.414 | 0.556 |
| 512 normal | 13.113 | 7.225 | 7.022 | 6.712 | **6.554** | 8.602 |
| 1024 normal | 95.209 | 52.865 | 52.163 | 49.032 | **41.647** | 44.933 |
| 1024 tiny | 91.006 | 48.098 | 46.535 | 45.450 | **39.349** | 44.145 |
| 1024 rows | 89.789 | 53.178 | 50.621 | **47.185** | failed | 55.032 |
| 1024 contraction | 77.918 | 51.743 | 48.776 | **47.646** | failed | 57.056 |

[Inputs](benchmark.py) use standard normals, a tiny variant scaling X and XY by $2^{-70}$ on each side, and two regional stress cases. Adaptive used one block for normal and tiny and two for the others. Contraction error ratio fell from about 54 to $3.8\cdot10^{-15}$.

At 1,024 normal, seven won 15/15 against nine, 13/15 against PyTorch and 15/15 against JAX. Only three inputs were independent. Median CPU/wall ratios were 1.42 and 6.75 for seven and JAX on a shared host.

## Within each backend

Nested jvp versus native normalization, seven products and reconstruction, JIT for JAX and eager for PyTorch. Normal inputs at 1,024.

| Backend | Initial Standard → seven | Three more inputs Standard → seven |
|---|---:|---:|
| JAX | 95.209 → 74.637 | 84.046 → 76.307 |
| PyTorch | 52.865 → 51.870 | 47.284 → 44.763 |
| Accelerate direct | 49.032 → 41.647 | 44.184 → 40.024 |

PyTorch initially won 8/15 with seven. Tiny inputs reversed this, 48.098 → 57.810. Later centered runs gave 42.110 normal and 54.954 contraction. Under limits direct seven took 91.553 versus PyTorch 104.778 and JAX 75.483. JAX CPU/wall was 8.06, precluding a single-thread interpretation. First-input dispatch traces and optimized HLO showed nine versus seven products. Static dots differ from hardware counts. [Arithmetic proof](proof.md)

## Replay

Shuffle each iteration after input staging, JIT, warmup and checks. Include scaling, split decisions, copies, output allocation and reconstruction and JAX synchronization. Exclude framework conversion. GPU, compiled PyTorch and further differentiation remain untested.

```sh
python3 -m pip install -r requirements-bench.txt
export JAX_PLATFORMS=cpu JAX_ENABLE_X64=true
unset VECLIB_MAXIMUM_THREADS OPENBLAS_NUM_THREADS OMP_NUM_THREADS XLA_FLAGS
python3 benchmark.py --output run.csv
python3 benchmark.py --methods torch jax autograd centered --seeds 809 919 1019 --cases 1024:normal 1024:inner --output repeat.csv
VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 XLA_FLAGS=--xla_cpu_multi_thread_eigen=false python3 benchmark.py --output limited.csv
python3 benchmark.py --summary results/default.csv
```

| Condition | Trials | Environment and audit |
|---|---|---|
| Default | [CSV](results/default.csv) | [JSON](results/default.json) |
| Limited | [CSV](results/limited.csv) | [JSON](results/limited.json) |
| Repeat | [CSV](results/repeat.csv) | [JSON](results/repeat.json) |
