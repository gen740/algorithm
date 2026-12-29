# Ten studies in exact computation

[Archive](../README.md) · [Prior work](../NOVELTY.md)

The table separates constructions from proposed lower bounds and generalizations. A smaller count than a cited construction does not establish priority or a speedup. Counts use different units across rows.

| Study | Claim | Evidence and scope |
|---|---|---|
| [Alternating matrices](exterior/README.md) | n(n−1)/2 + n−1 products in characteristic other than two | Known optimum of Fawzi et al. and Liu. The local proof assumes 2 is invertible |
| [Fourier and cosine transforms](../fft/flops/README.md) | 1,128 real operations for the complex 64-point DFT | Exact circuit and checks for related transforms. FMA costs two |
| [Polynomial coverage](contact/README.md) | d(14) ≥ 180 and d(20) ≥ 323 | Complex closure using a published thirteen-product certificate. No optimality claim |
| [Determinant](determinant/README.md) | Order 9 uses 17,903 row-separated terms versus 20,901 | Exact certificates for orders 6–9, constructive counts for higher orders |
| [Odd cubic tensors](odd-slices/README.md) | Proposed complex CP rank upper bound n(n+1)/2 − 1 for odd n ≥ 5 | Written argument pending review. Examples exercise the shifts only |
| [Plurality](plurality/README.md) | 3k adaptive triples for 4k+2 balls of three colours, k ≥ 2 | Two reductions and checked finite strategies, matching a published lower bound |
| [Hamming queries](hamming/README.md) | 15 fixed distances identify 30 bits | Two seeds and checked compositions |
| [Selection](selection/README.md) | Top six of fourteen in 33 comparisons | All binary inputs and an order argument |
| [Rectangular products](../matrix-multiplication/shared-blocks/README.md) | 42 shapes, 44 formulas | Integer certificates and rational recipes with external inputs |
| [Cubic Taylor products](../automatic-differentiation/cubic-jets/README.md) | 22 and 50 products | Upper constructions checked. Written lower bound pending review |

## Three further studies

Run `python3 -BS exterior/check.py`, `python3 -BS contact/contact.py` and
`python3 -BS ../fft/flops/exact.py --replay ../fft/flops/fft64.json` here.
The [transform instructions](../fft/flops/README.md#check-the-outputs)
cover the longer checks. These studies follow research snapshot
`bb2f1243c`. They use hand-derived mathematics and finite searches.
The polynomial center retains [its MIT license](contact/box13.LICENSE).

## Reproduce the five earlier additions

Run here with Python 3.11+ and a C++20 compiler. The determinant check compiles in a temporary directory. The final two studies above have separate instructions, including the matrix data sources.

```sh
set -e
python3 -BS determinant/check_det.py
python3 -BS odd-slices/check_slices.py
python3 -BS plurality/check_plurality.py
python3 -BS plurality/check_weighted.py
python3 -BS plurality/check_eight.py
python3 -BS hamming/check_hamming.py
python3 -BS selection/check.py
```

The determinant search can also be replayed with `python3 -BS determinant/search.py`. The proofs and code were adapted from the author's research tree on 29 December 2026 JST. The determinant and slice studies follow revision `b2472cc06`. The three discrete studies use a working snapshot. Their certificates are included here. The search rules and mathematical arguments were designed with human and language-model assistance. The machine searches selected decompositions, finite strategies, question matrices and comparator sequences. These results do not establish that a learned policy improved itself.
