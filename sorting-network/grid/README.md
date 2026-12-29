# Sorting 224 and 256 keys under depth limits

[Catalogue](../README.md) · [Checker](check.py) · [Component arrays](parts.json) · [Attribution](THIRD_PARTY.md)

Each JSON file gives a complete fixed sequence of zero-based wire pairs. For each pair `[a,b]`, put the smaller key on a and the larger on b. Outputs are in ascending wire order. The depth is the longest chain of comparisons sharing wires. Each row compares comparator counts at **the same depth**.

| Inputs | Layers | Reference | This array | Saved | First + second pass + merger |
|---:|---:|---:|---:|---:|---|
| 224 | 38 | [3,137][sf] | [3,103](Sort_224_3103_38.json) | 34 | 816 + 844 + 1,443 |
| 256 | 36 | [3,651][bp] | [3,629](Sort_256_3629_36.json) | 22 | 960 + 964 + 1,705 |
| 256 | 35 | [3,655][bp] | [3,649](Sort_256_3649_35.json) | 6 | 976 + 968 + 1,705 |

[sf]: https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/README.md
[bp]: https://github.com/brianpursley/sorting-networks/blob/v1.3.0/README.md

On 29 December 2026 we compared [SortForge][sf] at 224 inputs and [Pursley v1.3.0][bp] at 256 inputs. With one more layer than the first two rows, [Akiba](https://hexagonmath.org/pdf/2612.05751v1#page=2) has **3,099 / 39** and [Ghaffar](https://github.com/Syed-ghaffar/young-merge/blob/49c62d67e1736aeb998a0eb6917d4d989a1a2550/sorting/README.md) has **3,625 / 37**. Neither minimum size at a fixed depth nor priority is established here.

## How the depth changes

We kept the grid merger strategy and varied the sorters for the individual grid lines. A backward pass through the merger gives each input a latest arrival time. A shorter path to one output can pay for a longer path to another. For example, the 224-input array spends four extra comparators on the second pass relative to the 3,099 construction and finishes one layer earlier.

A dedicated search selected line sorters, pass order and reflections of the four submergers. The 35-layer array sorts rows first and reflects quarters 0 and 2. The 36-layer array sorts columns first and reflects 0, 1 and 2. The 224-input array sorts columns first and reflects 0 and 1. People and language models supplied the search procedure and component library. We have no evidence attributing this improvement to a trained policy.

## Exact verification

Run `python3 -BS check.py` in this directory with Python 3.11 or later. No network access or solver is needed. The checker reads the flat circuits, counts their gates and recomputes the depth. Thresholding commutes with compare-exchange, and any inversion survives some threshold. It suffices to check binary keys. Each comparison preserves the multiset.

1. Arrange the wires in a grid of 14 or 16 rows and 16 columns. Each 2 × 2 tile occupies four consecutive wires, in row order. For example grid position (3, 4) maps to wire 42. Check every line of both passes on all binary inputs. Sorting the second axis preserves the first axis since each order statistic is monotone. The zeros now form a top-left diagram with nonincreasing row lengths.
2. For the reference merger, separate positions by their row and column parities. Each quarter is itself a diagram. Check the submerger and its reflection on every such diagram. A sorted quarter is determined by its zero count. Compute all reachable quadruples of counts by extending each row with every length allowed by the previous one. Check the final join on every quadruple.
3. Compare the actual merger with this reference. Moving backwards, peel the maximal suffix confined to each end of width 33 or 37. Move gates only past disjoint gates. In the remaining interior each wire must see the same ordered list of partners. This identifies every comparison by its pair and occurrence number and fixes all dependencies. Only the order of independent gates can differ.
4. If the grid has at least as many zeros as the low end has wires, the reference puts only zeros there. The end's comparisons preserve its count, so its input is already all zeros. Otherwise enumerate every diagram below that area and compare both suffix outputs bit for bit. Reflect wires and complement keys for the high end. Reflection preserves this grid layout and the two ends are disjoint.

| Inputs | Diagrams per quarter | Joint populations | Small diagrams per end |
|---:|---:|---:|---:|
| 224 | 6,435 | 18,138 | 36,790 |
| 256 | 12,870 | 24,968 | 82,632 |

The checker also perturbs the 224-input interior and last comparator separately, keeping size and depth unchanged. Both changes must be rejected.

## Sources

The auxiliary arrays Y7, J7, Y8 and J8 and parts of the networks derive from [Akiba's archive](https://github.com/iwiwi/algorithm-proofs/tree/6d4b5eb6c1ba0f9a880652b9c4fa7b3c0e65b14e/02-Smaller-sorting-networks-for-23-input-sizes). We combined the arrays into one JSON file and adapted the finite checks. The submitted circuits use the placement and orientation changes above. See the [Apache 2.0 license](../../LICENSES/Apache-2.0.txt) and the [upstream notices](THIRD_PARTY.md) for Young Merge, SortForge and SorterHunter. The notices describe the upstream project. Third-party terms continue to apply.
