# Twenty networks from 112 to 524,288 inputs

[Catalogue](../README.md) · [Checker](check.py) · [24 December report](dec24.json) · [26 December report](dec26.json)

At 761 inputs use 16,046 comparators for 59 layers or 16,045 for 62. At 192 the same size saves three layers.

## Comparison by width

The baseline is the **This work** column of [Akiba v1, Table 1](https://hexagonmath.org/2612.05751v1). Entries give size / depth. Positive savings and negative depth differences improve the baseline.

| Inputs | Baseline | Circuit | Comparators saved | Depth change |
|---:|---:|---:|---:|---:|
| 112 | 1,197 / 31 | [1,193 / 31](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_112_1193_31.u32le.xz) | 4 | +0 |
| 192 | 2,527 / 40 | [2,527 / 37](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_192_2527_37.u32le.xz) | 0 | -3 |
| 200 | 2,698 / 40 | [2,696 / 39](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_200_2696_39.u32le.xz) | 2 | -1 |
| 208 | 2,820 / 42 | [2,815 / 40](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_208_2815_40.u32le.xz) | 5 | -2 |
| 240 | 3,379 / 42 | [3,375 / 40](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_240_3375_40.u32le.xz) | 4 | -2 |
| 761 | 16,052 / 60 | [16,045 / 62](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_761_16045_62.u32le.xz) | 7 | +2 |
| 761 | 16,052 / 60 | [16,046 / 59](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/circuits/Sort_761_16046_59.u32le.xz) | 6 | -1 |
| 768 | 16,163 / 60 | [16,161 / 62](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_768_16161_62.u32le.xz) | 2 | +2 |
| 1,024 | 23,035 / 61 | [23,031 / 57](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_1024_23031_57.u32le.xz) | 4 | -4 |
| 1,536 | 39,653 / 73 | [39,639 / 75](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_1536_39639_75.u32le.xz) | 14 | +2 |
| 1,536 | 39,653 / 73 | [39,651 / 69](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/circuits/Sort_1536_39651_69.u32le.xz) | 2 | -4 |
| 2,048 | 55,917 / 75 | [55,911 / 72](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_2048_55911_72.u32le.xz) | 6 | -3 |
| 3,072 | 95,171 / 91 | [95,145 / 91](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_3072_95145_91.u32le.xz) | 26 | +0 |
| 3,072 | 95,171 / 91 | [95,153 / 86](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_3072_95153_86.u32le.xz) | 18 | -5 |
| 4,096 | 133,119 / 90 | [133,099 / 83](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_4096_133099_83.u32le.xz) | 20 | -7 |
| 16,384 | 731,731 / 119 | [731,727 / 119](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/circuits/Sort_16384_731727_119.u32le.xz) | 4 | +0 |
| 32,768 | 1,683,915 / 138 | [1,683,911 / 136](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/circuits/Sort_32768_1683911_136.u32le.xz) | 4 | -2 |
| 131,072 | 8,715,151 / 165 | [8,715,143 / 165](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/circuits/Sort_131072_8715143_165.u32le.xz) | 8 | +0 |
| 262,144 | 19,616,373 / 193 | [19,615,339 / 190](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_262144_19615339_190.u32le.xz) | 1,034 | -3 |
| 524,288 | 43,850,475 / 215 | [43,848,909 / 212](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_524288_43848909_212.u32le.xz) | 1,566 | -3 |

At 761, 768 and 1,536 one option increases depth. Only 768 lacks a point improving one metric with no loss on the other. At 3,072 eight extra gates save five layers from 91.

## Where the changes occur

- **192.** Replace 78 gates on each 34-wire end of a 12×16 grid at equal size. Check 39,773 cases per end. At depth 37 this cuts [SortForge](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/README.md) from 2,529 to 2,527. [Rewiring](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/depth.py)
- **1,024.** Each 37-wire end drops from 102 to 100. Equal-size edits also shorten paths. Check 90,870 cases per side. This saves six from [Young Merge's 23,037 at depth 57](https://github.com/Syed-ghaffar/young-merge/blob/49c62d67e1736aeb998a0eb6917d4d989a1a2550/sorting/README.md) and four from the 61-layer baseline.
- **4,096.** The [earlier decomposition](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/PROOF.md#4096-inputs) used 133,111 / 86. Reuse a 2,048 merger twice and replace 81 gates by 79 on each 33-wire end to reach 133,099 / 83.
- **262,144 and 524,288.** Repeating savings of four and six across 256 columns improves the [previous circuits](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/README.md#december-24-archive) by 1,024 and 1,536. At the largest size the earlier saving of 30 brings the total to 1,566. [Expansion](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/large.py)

## Why composition works

Column sorting followed by row sorting preserves column order through monotone row zero counts. This leaves staircase inputs. Isolate a terminal block on the first $w$ wires by commuting only disjoint gates. With at least $w$ zeros its outputs and therefore inputs must be all zero. Enumerate staircases with fewer zeros and use reversal and complementation at the opposite end. The 4,096 case checks 41,365 per end.

[Akiba, Sections 3–5](https://hexagonmath.org/2612.05751v1) supplies the recursive argument. The scripts check finite cases, parts, placement, joins and the final sequence. [Proof assumptions](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/PROOF.md). Recompute availability depths and compare every decoded byte, including 350,791,272 bytes for the largest circuit.

## Replay

From this directory the first command checks metadata. The remaining commands fetch the pinned source and replay [five](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/verify.py) and [fifteen](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/certify.py) constructions, comparing complete reports including decoded SHA-256. The composition lemmas remain outside Lean.

```sh
python3 -E -B -S check.py
git clone https://github.com/gen740/sort.git sort-public
git -C sort-public checkout --detach e4dcf9d383fa8b8c2617cef35877a8901678762f
python3 -E -B -S check.py --replay sort-public
```
