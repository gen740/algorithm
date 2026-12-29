# Reflect16 on Apple M3 Max

[All measured patches](../README.md) · [Section 7 results](../../paper/RESULTS.md) · [Recompute the timings](../../paper/README.md#radix-16-codelets)

[Patch against FFTW a7b679c5](reflect16.patch) · [Results](summary.csv) · [Original seeds](original/auto/regss/) · [Second set](heldout/auto/regss/)

The AArch64 path uses FCMLA when the target defines __ARM_FEATURE_COMPLEX. It stores one cosine and sine per twiddle (FFTW t1), down from four doubles (t2), and uses rotated complex multiply-adds within the butterfly. Other targets retain t2. The patch changes only the codelet list and reflect16.c. The 21,838-gate full solver is a separate experiment.

## Forward FFTW_MEASURE

| N | Stock µs | Patched µs | Paired saving | Second set saving |
|---:|---:|---:|---:|---:|
| 256 | 0.272 | 0.245 | 9.51% | 11.37% |
| 512 | 0.594 | 0.576 | 4.40% | 5.26% |
| 1,024 | 1.319 | 1.242 | 5.80% | 7.00% |
| 4,096 | 7.428 | 6.637 | 10.04% | 9.43% |

Each set used ten fresh processes on one Mac. Timings are per transform for the original seeds. We took the median of 20 alternating pairs in each process, then the median across processes, separately for times and paired savings. Planning was excluded. Both directions, both modes and all plan choices are included in the CSVs. macOS selected the core. The two sets share a machine and build.

Run `python3 summary.py` to check and summarize the logs. Run `bash reproduce.sh FFTW_TARBALL FFTW_GIT NEW_DIRECTORY` on an FCMA-capable Apple Silicon Mac with Apple Clang and the build tools in the parent directory's instructions. The harness adapts the kernel test to the compact coefficient layout. The measured candidate was relinked using the original build's link command with only the codelet object replaced. The script builds both libraries from source. [FFTW verification](verify.txt) covers complex forward/backward transforms in and out of place.

## Fixed-plan diagnostics

The [diagnostic driver](source/fixed.c) uses the FFTW test hook only in its own process. The automatic results above use the public API without hooks. Raw files in fixed/ record seed, length, sign, byte offset, plan, round and ns. Corresponding plan logs replace the last two columns with a match flag and plan text. S and T denote stock and Reflect twiddle steps. 1 and 2 identify the stock leaf family and R denotes a Reflect leaf. Trials used four seeds with 20 rounds each. The exploratory variants were the published codelet (base), fixed row pitches (pitch), generated 32/64-point leaves (big), compact FCMLA twiddles alone (fc), and the selected codelet (final). Only the selected candidate is in the patch.
