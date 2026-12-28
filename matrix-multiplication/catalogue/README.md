# 74 rectangular matrix multiplication programs

[Matrix products](../README.md) · [Records](records.csv) · [Checker](check.py) · [Sources and licenses](NOTICE.md)

Seven of 55 direct comparisons beat the cited rational upper bounds. At 10×15×16 the direct count is 2,400, the rational comparison 1,482 and the ternary circuit 1,464 plus 6,756 additions or subtractions. Runtime remains unmeasured.

| Allowed baseline coefficients | Improvements | Interpretation |
|---|---:|---|
| Ternary | 52 | Linear maps require only addition and subtraction |
| Integer | 30 | 27 ternary and three using larger magnitudes |
| Rational | 7 | Integer circuits below a baseline allowing fractions |

Counts overlap. At 2×9×16, 216 beats 218 integer but misses 213 rational. Exclude the [19 derived cases](#19-derived-shapes) classified by splits and tensor products through dimension 16. Some constructions recur across sizes.

| Shape | Prior → here | Saved |
|---|---:|---:|
| [10×15×16](circuits/10x15x16.slp) | 1,482 → 1,464 | 18 |
| [13×14×16](circuits/13x14x16.slp) | 1,796 → 1,793 | 3 |
| [2×7×13](../2x7x13/README.md) | 139 → 138 | 1 |
| [2×7×14](circuits/2x7x14.slp) | 149 → 148 | 1 |
| [4×12×13](circuits/4x12x13.slp) | 422 → 421 | 1 |
| [8×8×13](circuits/8x8x13.slp) | 559 → 558 | 1 |
| [8×8×14](circuits/8x8x14.slp) | 595 → 594 | 1 |

## Comparison and checks

See [Perminov](https://arxiv.org/abs/2606.02480). The 26 December 2026 snapshot combines the [original table](https://github.com/dronperminov/FastMatrixMultiplication/blob/441aea55ff2aad364cc2cee7e0d1d77012af6bd6/docs/ranks.md), [supplement](https://github.com/dronperminov/FastMatrixMultiplication/issues/39), [DzialoC](https://github.com/DzialoC/fmm-schemes/releases/tag/v1.0.0) and [MatMulCatalog](https://github.com/solven-eu/matmulcatalog/blob/1596e92f394f6410937185398cae350b0d479c85/docs/catalog.json). It includes [Jeserigk's 79](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-16-000056&version=1) rational at 2×3×16 and [Witteveen's 1,805](https://github.com/MerlijnW70/fmm-schemes/blob/e4c499ff6bd5ac7d7d58d35eccce9947c56888ec/schemes/13x14x16_m1805_ZT.json) ternary and integer at 13×14×16. The [updated comparison](https://github.com/dronperminov/FastMatrixMultiplication/blob/acc86862eef69fc63df4fdbf93be3dc3d5bf0b0c/docs/ranks.md) supplied no lower baseline for the listed cells. Commutativity-dependent plans are excluded.

`python3 -E -B -S check.py` expands every output into ordered terms. For dimensions $m,k,n$ there are $mn$ outputs with $mk\cdot kn$ coefficients each. The 139,329,390 checks include zeros and the ternary constraints on inputs and reconstruction. Literature baselines and classification are separate. [2×7×13](../../lean/Proofs/Matrix.lean) also has Lean proofs. Programs were assembled locally. Check the [redistribution caveats](NOTICE.md) before release.

## 55 direct comparisons

| Shape and program | Prior ternary / integer / rational | Coefficients | Products | Add/sub | Total |
|---|---|---|---:|---:|---:|
| [2×3×16](circuits/2x3x16.slp) | 80 / 80 / 79 | ternary | **79** | 278 | 357 |
| [2×6×8](circuits/2x6x8.slp) | 75 / 74 / 74 | ternary | **74** | 323 | 397 |
| [2×6×11](circuits/2x6x11.slp) | 103 / 102 / 102 | ternary | **102** | 487 | 589 |
| [2×7×9](circuits/2x7x9.slp) | 99 / 99 / 96 | ternary | **97** | 527 | 624 |
| [2×7×10](circuits/2x7x10.slp) | 109 / 107 / 107 | ternary | **108** | 595 | 703 |
| [2×7×11](circuits/2x7x11.slp) | 120 / 120 / 117 | ternary | **118** | 691 | 809 |
| [2×7×15](circuits/2x7x15.slp) | 161 / 159 / 158 | ternary | **159** | 821 | 980 |
| [2×7×16](circuits/2x7x16.slp) | 170 / 168 / 168 | ternary | **168** | 954 | 1122 |
| [4×8×11](circuits/4x8x11.slp) | 253 / 253 / 252 | ternary | **252** | 983 | 1235 |
| [4×11×12](circuits/4x11x12.slp) | 362 / 356 / 356 | ternary | **361** | 1600 | 1961 |
| [4×12×12](circuits/4x12x12.slp) | 389 / 389 / 388 | ternary | **388** | 1677 | 2065 |
| [4×12×13](circuits/4x12x13.slp) | 423 / 423 / 422 | ternary | **421** | 1871 | 2292 |
| [4×12×14](circuits/4x12x14.slp) | 455 / 455 / 452 | ternary | **453** | 2022 | 2475 |
| [4×12×15](circuits/4x12x15.slp) | 486 / 486 / 480 | ternary | **480** | 2215 | 2695 |
| [4×13×15](circuits/4x13x15.slp) | 533 / 531 / 520 | ternary | **532** | 2174 | 2706 |
| [4×13×16](circuits/4x13x16.slp) | 560 / 552 / 548 | ternary | **558** | 2381 | 2939 |
| [4×14×16](circuits/4x14x16.slp) | 595 / 581 / 581 | ternary | **594** | 2708 | 3302 |
| [4×15×16](circuits/4x15x16.slp) | 640 / 617 / 617 | ternary | **624** | 3057 | 3681 |
| [6×8×15](circuits/6x8x15.slp) | 484 / 484 / 480 | ternary | **480** | 2098 | 2578 |
| [6×9×15](circuits/6x9x15.slp) | 538 / 537 / 529 | ternary | **537** | 2248 | 2785 |
| [6×9×16](circuits/6x9x16.slp) | 572 / 568 / 552 | ternary | **568** | 2440 | 3008 |
| [6×12×15](circuits/6x12x15.slp) | 699 / 699 / 686 | ternary | **696** | 3212 | 3908 |
| [6×13×14](circuits/6x13x14.slp) | 730 / 729 / 716 | ternary | **729** | 3033 | 3762 |
| [6×13×16](circuits/6x13x16.slp) | 811 / 811 / 798 | ternary | **810** | 3509 | 4319 |
| [6×15×16](circuits/6x15x16.slp) | 920 / 912 / 912 | ternary | **912** | 4250 | 5162 |
| [8×8×13](circuits/8x8x13.slp) | 559 / 559 / 559 | ternary | **558** | 2272 | 2830 |
| [8×8×14](circuits/8x8x14.slp) | 595 / 595 / 595 | ternary | **594** | 2592 | 3186 |
| [8×8×15](circuits/8x8x15.slp) | 626 / 624 / 624 | ternary | **624** | 2834 | 3458 |
| [8×11×12](circuits/8x11x12.slp) | 685 / 684 / 676 | ternary | **684** | 2842 | 3526 |
| [8×12×15](circuits/8x12x15.slp) | 914 / 914 / 904 | ternary | **912** | 4120 | 5032 |
| [9×9×15](circuits/9x9x15.slp) | 794 / 794 / 760 | ternary | **782** | 3270 | 4052 |
| [9×10×11](circuits/9x10x11.slp) | 654 / 653 / 640 | ternary | **653** | 2666 | 3319 |
| [9×11×14](circuits/9x11x14.slp) | 890 / 889 / 882 | ternary | **889** | 3899 | 4788 |
| [9×12×14](circuits/9x12x14.slp) | 954 / 948 / 940 | ternary | **948** | 4332 | 5280 |
| [9×13×14](circuits/9x13x14.slp) | 1040 / 1039 / 1024 | ternary | **1039** | 4606 | 5645 |
| [9×14×14](circuits/9x14x14.slp) | 1120 / 1114 / 1101 | ternary | **1114** | 5023 | 6137 |
| [10×13×16](circuits/10x13x16.slp) | 1326 / 1320 / 1309 | ternary | **1311** | 5688 | 6999 |
| [10×14×16](circuits/10x14x16.slp) | 1403 / 1403 / 1393 | ternary | **1395** | 6495 | 7890 |
| [10×15×15](circuits/10x15x15.slp) | 1389 / 1387 / 1385 | ternary | **1387** | 6114 | 7501 |
| [10×15×16](circuits/10x15x16.slp) | 1484 / 1484 / 1482 | ternary | **1464** | 6756 | 8220 |
| [11×12×12](circuits/11x12x12.slp) | 993 / 991 / 968 | ternary | **991** | 4370 | 5361 |
| [11×12×16](circuits/11x12x16.slp) | 1306 / 1293 / 1278 | ternary | **1304** | 5797 | 7101 |
| [11×14×16](circuits/11x14x16.slp) | 1540 / 1540 / 1520 | ternary | **1538** | 6733 | 8271 |
| [12×12×15](circuits/12x12x15.slp) | 1320 / 1320 / 1280 | ternary | **1296** | 6057 | 7353 |
| [12×13×14](circuits/12x13x14.slp) | 1373 / 1373 / 1352 | ternary | **1369** | 6069 | 7438 |
| [12×14×14](circuits/12x14x14.slp) | 1472 / 1470 / 1442 | ternary | **1461** | 6608 | 8069 |
| [12×14×15](circuits/12x14x15.slp) | 1546 / 1543 / 1528 | ternary | **1536** | 7150 | 8686 |
| [13×14×16](circuits/13x14x16.slp) | 1805 / 1805 / 1796 | ternary | **1793** | 7978 | 9771 |
| [14×14×16](circuits/14x14x16.slp) | 1939 / 1939 / 1866 | ternary | **1923** | 8534 | 10457 |
| [14×15×15](circuits/14x15x15.slp) | 1894 / 1892 / 1836 | ternary | **1892** | 8305 | 10197 |
| [14×15×16](circuits/14x15x16.slp) | 2032 / 2030 / 2010 | ternary | **2028** | 8590 | 10618 |
| [15×15×15](circuits/15x15x15.slp) | 2058 / 2058 / 1977 | ternary | **2050** | 9200 | 11250 |
| [2×7×13](../2x7x13/2x7x13.slp) | 140 / 139 / 139 | integer | **138** | 724 | 862 |
| [2×7×14](circuits/2x7x14.slp) | 150 / 149 / 149 | integer | **148** | 856 | 1004 |
| [2×9×16](circuits/2x9x16.slp) | 218 / 218 / 213 | integer | **216** | 1316 | 1532 |

## 19 derived shapes

| Shape and program | Prior ternary / integer / rational | Coefficients | Products | Add/sub | Total |
|---|---|---|---:|---:|---:|
| [2×6×15](circuits/2x6x15.slp) | 140 / 138 / 138 | ternary | **139** | 578 | 717 |
| [2×6×16](circuits/2x6x16.slp) | 150 / 147 / 147 | ternary | **148** | 585 | 733 |
| [2×8×13](circuits/2x8x13.slp) | 160 / 159 / 156 | ternary | **159** | 795 | 954 |
| [2×9×15](circuits/2x9x15.slp) | 207 / 205 / 200 | ternary | **206** | 1115 | 1321 |
| [2×10×14](circuits/2x10x14.slp) | 217 / 211 / 206 | ternary | **216** | 1093 | 1309 |
| [2×10×16](circuits/2x10x16.slp) | 248 / 240 / 234 | ternary | **247** | 1271 | 1518 |
| [2×11×13](circuits/2x11x13.slp) | 221 / 217 / 210 | ternary | **220** | 1188 | 1408 |
| [2×11×14](circuits/2x11x14.slp) | 238 / 226 / 226 | ternary | **236** | 1272 | 1508 |
| [2×11×15](circuits/2x11x15.slp) | 256 / 248 / 240 | ternary | **254** | 1354 | 1608 |
| [2×11×16](circuits/2x11x16.slp) | 272 / 259 / 254 | ternary | **270** | 1263 | 1533 |
| [2×12×15](circuits/2x12x15.slp) | 278 / 267 / 259 | ternary | **277** | 1351 | 1628 |
| [2×12×16](circuits/2x12x16.slp) | 295 / 275 / 275 | ternary | **294** | 1452 | 1746 |
| [2×13×15](circuits/2x13x15.slp) | 300 / 279 / 279 | ternary | **298** | 1460 | 1758 |
| [2×13×16](circuits/2x13x16.slp) | 318 / 305 / 297 | ternary | **316** | 1556 | 1872 |
| [2×14×15](circuits/2x14x15.slp) | 319 / 306 / 301 | ternary | **318** | 1504 | 1822 |
| [2×14×16](circuits/2x14x16.slp) | 338 / 331 / 320 | ternary | **336** | 1758 | 2094 |
| [2×15×15](circuits/2x15x15.slp) | 343 / 332 / 322 | ternary | **341** | 1804 | 2145 |
| [2×15×16](circuits/2x15x16.slp) | 364 / 354 / 343 | ternary | **362** | 2029 | 2391 |
| [2×16×16](circuits/2x16x16.slp) | 388 / 377 / 366 | ternary | **386** | 2051 | 2437 |
