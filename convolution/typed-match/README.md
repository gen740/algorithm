# Identifying a unique typed overlap with one convolution

[Home](../../README.md) · [67 predicates](joint.tsv) · [Checks](check.py) · [Lean](../../lean/Proofs/TypedMatch.lean)

Shift two strings with three marks and a blank. Any two marks count, even different ones. Encode A, B, C as **7, 5, 6**, blanks as zero. Reverse the right string and convolve once over integers.

| Sum | Meaning |
|---|---|
| 0 | Empty |
| 49, 42, 35, 36, 30, 25 | Exactly one AA, AC, AB, CC, CB or BB respectively |
| ≥50 | Multiple. Retain residue modulo six |

`A.B.` against `.CB.` gives BB and 25. Shifting the right string left gives AC and 42. Against `C.A.` the sum is 77. Two events cost at least 50 at any length. The sum need not recover positions or multiplicities.

## Origin

For paths with costs 0,1,2 the original search chose (19,5,18) to recover the minimum and tie count through four paths. Later enumeration produced [67 predicates](joint.tsv) for unlimited length. The smaller code preserves them. There are 63 nonempty subsets of pair types to test for unique membership, plus presence, parity, residue modulo three and parity distinguishing empty. The old and new codes agree modulo six.

Exactly thirteen joint outputs occur, one empty, six singleton and six multiple residues. Two through seven BB events realize every multiple residue. [Checker](check.py) verifies all 78 transitions on six inputs. Blanks are ignored. These predicates share one state machine.

## Also recovering minimum cost and ties

Use identical positive integer codes on both sides and decode only the sum. Always require all predicates at arbitrary length.

| Additional cost range | Minimum maximum | A, B, C | Largest single |
|---|---:|---|---:|
| 1 | 7 | 7,5,6 | 49 |
| 2 | 12 | 7,11,12 | 144 |
| 3 | 18 | 11,13,18 | 324 |
| 4 | 19 | 19,5,18 | 361 |

With (7,5,6), AA + AB and two AC events both yield 84. Their minima and tie counts differ.

## Verification

1. Require distinct single products unreachable by sums of two or more. Positivity bounds the reachable-sum test by the largest singleton. [smaller and noSmall](../../lean/Proofs/TypedMatch.lean) prove collisions for the twenty sorted triples bounded by six. Equal codes already collide.
2. Divide the six candidate products by their gcd to get w. Let v be the six original products. Recovering residues for arbitrary lengths is equivalent to $kw\equiv v\pmod6$ for some integer k. Sufficiency follows by summing. Split any integer relation on w into positive and negative parts. Their equal sums force the same residue for v. Take $u\cdot w=1$ by Bézout and apply this to $e_i-w_i u$ to obtain $k=u\cdot v$.
3. Enumerate 5,814 ordered distinct triples up to 19, then test all multisets through four events. A feasible maximum of 19 bounds the search. Python establishes the last three rows.
4. [recover](../../lean/Proofs/TypedMatch.lean) proves decoding for arbitrary lists. Python checks the 67 rows and all 65,536 length-four pairs against [seven products](../../matrix-multiplication/cubic-polynomial/README.md).

Run `python3 -E -B -S convolution/typed-match/check.py`. Start at state zero and index `operation` by state and `labels` in the pair order above.

[Bringmann, Fischer and Nakos](https://arxiv.org/abs/2107.07625) address sparse nonnegative convolution. Here the objective is maximum code. Up to n overlaps need sums through 49n and possibly wider intermediates. Overflow invalidates the proof.
