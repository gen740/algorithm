# Eleven keys separate mean-optimal and worst-case-optimal sorting

[Algorithm studies](../../README.md) · [Lean proof](lean/README.md) · [Proof and checker design](proof.md) · [Prior work](prior-art.md) · [Replay](check.py)

**Eleven is the first number of keys for which no comparison sort minimizes both costs.** This gives a counterexample to simultaneous optimality and answers in the affirmative the question raised by Donald Knuth in *The Art of Computer Programming*, Vol. 3, §5.3.1, second edition, p. 193.

Consider a deterministic adaptive sort of distinct labeled keys. Each query compares two keys, and its answer may determine which pair to compare next. All orders are equally likely. We count key comparisons along a path in a decision tree. Fixed sorting networks and swap counts have different cost models.

## The gap

Write $F(n)$ for the least total number of comparisons over all $n!$ input orders. Write $F_h(n)$ for the same minimum when no input may take more than $h$ comparisons. Dividing by $n!$ gives the mean.

| Optimization at 11 keys | Minimum total | Mean | Maximum in witness | Decision tree |
|---|---:|---:|---:|---|
| Minimize the mean | 1,011,271,936 | 25.33449415 | 27 | [961 stored states](programs/11.hex) |
| Minimize the mean subject to a maximum of 26 | 1,011,283,712 | 25.33478916 | 26 | [925 stored states](programs/11h26.hex) |

A binary tree of height 25 can distinguish at most $2^{25}=33{,}554{,}432$ orders, fewer than $11!=39{,}916{,}800$. The second witness attains height 26, so the minimum worst case is exactly 26. Requiring that height costs

$$
\frac{F_{26}(11)-F(11)}{11!}
=\frac{11{,}776}{39{,}916{,}800}
=\frac{46}{155{,}925}
$$

extra comparisons on average. The strict inequality rules out **every** simultaneous optimum. Merely finding one mean-optimal tree of height 27 would leave open a tie at height 26.

Both witnesses were also executed on all 39,916,800 permutations apiece.

| Comparisons | Unrestricted witness | Height-26 witness |
|---:|---:|---:|
| 24 | 617,984 | 638,976 |
| 25 | 25,347,328 | 25,275,136 |
| 26 | 13,933,056 | 14,002,688 |
| 27 | 18,432 | 0 |

For each size from 2 through 10, the checker exhibits a mean-optimal tree of height $\lceil\log_2(n!)\rceil$. One key needs no comparisons. This establishes minimality of the counterexample size.

## Reproduce the result

Use Python 3.9+ and a C++20 compiler supporting `unsigned __int128` (Clang or GCC). The standard libraries suffice. From this directory run

```sh
python3 -BS check.py --proof --all-orders
```

The final line should read

```text
Verified n=11 gap: 11776 total, 46/155925 mean
```

* **`--proof`** regenerates the two 11-key trees and the lower-bound tables, then checks both bounds independently of the search. It needs a few hundred MiB of RAM and temporary storage for one table at a time. The tables are generated locally.
* **`--all-orders`** additionally executes each sorter on every permutation and checks the returned order and exact comparison histogram. This flag alone checks constructions only at 11 keys.
* **No flags** checks the full decision trees through 11, runs 1,024 sample executions per tree and regenerates lower bounds through 10. This is the quick check run by the repository index.

Use `CXX=clang++` or `CXX=g++` to select a compiler. The scripts write build products and hints to a temporary directory. To check the archived files against [SHA256SUMS](SHA256SUMS), run `shasum -a 256 -c comparison-sorting/eleven/SHA256SUMS` from the repository root.

## Lean verification

The [Lean 4 proof](lean/README.md) establishes the separation at 11 keys. It proves that the optimal worst case is 26 comparisons and that any procedure meeting this limit needs at least 1,011,283,712 comparisons in total. Another certified procedure uses at most 1,011,271,936. This proves a gap of **at least 11,776**. The exact unrestricted minimum and the claim that 11 is the first such size come from the C++ study.

From this directory, run `python3 -BS lean/verify.py --full` with Lean 4.35.0 installed. The Lean kernel checks both constructions and the lower checker's soundness. Evaluating the large lower certificate uses one `native_decide`, so the result also relies on the Lean compiler and runtime. The script regenerates the certificate locally and audits the dependencies of the [final theorems](lean/Conclusion.lean.in).

## Scope and attribution

A dedicated, Codex-written partial-order search produced the witnesses and lower-bound hints. A separate C++ checker verifies the numerical results. The search uses fixed combinatorial rules. No learned policy or self-editing system was used to find or certify this counterexample. The Lean proof checks the proposed data independently of the C++ checker.

The [literature review](prior-art.md) separates the known method, earlier small cases and the specific 11-key separation. We welcome earlier references. No claim of world priority is made.

Original source code is under [Apache-2.0](../../LICENSES/Apache-2.0.txt). The notes and original decision-tree data are under [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt).
