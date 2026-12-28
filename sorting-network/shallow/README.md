# Reducing size at fixed depth

[Catalogue](../README.md) · [Checker](check.py) · [Search record](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/README.md#small-networks-35-36-49-inputs)

Independent gates run in parallel. With a budget of 15 layers the smaller 16-layer design at width 35 is infeasible.

| Inputs | Layers | Prior size | Archived | Saved | Relaxed depth |
|---:|---:|---|---|---:|---|
| 35 | 15 | [234][35] | [226](Sort_35_226_15.json) | 8 | [220 / 16][catalog] |
| 36 | 15 | [243][36] | [240](Sort_36_240_15.json) | 3 | [227 / 18][catalog] |
| 49 | 18 | [387][49] → [375][p] | [374](Sort_49_374_18.json) | 1 | [364 / 21][catalog] |

[Akiba's Table 1](https://hexagonmath.org/2612.05752v1) reduced depth by one. [Pursley](https://doi.org/10.5281/zenodo.25575446) subsequently improved 49 inputs. Recounting the four files gives savings of 13 and one at 49 against those two baselines. The 35-input design followed local edits and failing inputs, 36 used joint reconstruction and 49 used a decision diagram of permissible outputs on twelve wires with SAT wiring selection.

## All-input correctness

Binary comparators compute AND and OR. The [checker](../rup.py) refutes an adjacent 1,0. See the [threshold argument](../README.md#verification).

| Inputs | Proof | Derivations | Necessity within the sequence |
|---:|---|---:|---|
| 35 | [LRAT](proofs/Sort_35_226_15.lrat.gz) | 6,623 | Untested |
| 36 | [LRAT](proofs/Sort_36_240_15.lrat.gz) | 4,545 | [239 weight sets](proofs/Sort_36_240_15.dual.gz) force all 240 |
| 49 | [LRAT](proofs/Sort_49_374_18.lrat.gz) | 11,079 | [374 weight sets](proofs/Sort_49_374_18.dual.gz) force all 374 |

Lean verifies sorting and value conservation at [35](../../lean/Proofs/Sort35.lean), [36](../../lean/Proofs/Sort36.lean) and [49](../../lean/Proofs/Sort49.lean).

## Simultaneous deletions

Single deletions can miss compensating changes. The [necessity checker](necessity.py) marks small values and assigns binary weights to wire segments. Summing marked weights gives a score whose changes telescope. For each witness, try all four incoming mark patterns per gate. The original execution attains the local maximum and optional skips cannot exceed it. Any skip strictly reducing that maximum makes the final sorted score unreachable. Fix that gate for later witnesses. This excludes proper subsequences while leaving arbitrary rewiring open.

Run `python3 -E -B -S check.py` here for sizes, depths, three LRAT proofs and two deletion bounds. No SAT solver is required.

[35]: https://github.com/iwiwi/algorithm-proofs/blob/4c01183b848089b93f7c161ece2653c3b793a1b8/03-Shallower-sorting-networks-for-35-36-45-and-49-inputs/data/35-15.net
[36]: https://github.com/iwiwi/algorithm-proofs/blob/4c01183b848089b93f7c161ece2653c3b793a1b8/03-Shallower-sorting-networks-for-35-36-45-and-49-inputs/data/36-15.net
[49]: https://github.com/iwiwi/algorithm-proofs/blob/4c01183b848089b93f7c161ece2653c3b793a1b8/03-Shallower-sorting-networks-for-35-36-45-and-49-inputs/data/49-18.net
[p]: https://github.com/brianpursley/sorting-networks/blob/v1.3.0/networks/Sort_49_375_18.json
[catalog]: https://bertdobbelaere.github.io/sorting_networks_extended.html
