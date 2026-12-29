# Eleven keys in Lean 4

[Question and references](../prior-art.md) · [Comparison programs](../programs) · [The final statements](Conclusion.lean.in)

`Eleven.knuth11` states that no deterministic, adaptive pair-comparison sort of eleven distinct keys minimizes both the worst case and the uniform mean. Each of the 39,916,800 possible relative orders has equal weight, so comparing means is equivalent to comparing total path lengths.

`Eleven.knuthAll` expresses the same result for procedures whose output agrees with the input on every pairwise order, with no requirement that the returned representation be canonical. [Semantics.lean](Semantics.lean) shows that normalization of output labels preserves every comparison cost.

The proof uses two different witnesses. The first sorts in at most 26 comparisons. The second uses at most 1,011,271,936 comparisons summed over all input orders. The lower certificate forces every sort of height at most 26 to use at least 1,011,283,712 in total. The gap of **at least 11,776** rules out a tie between the two objectives.

| Statement | Lean name | Evaluation |
|---|---|---|
| Exactly one representative per relative order | `sep`, `count11`, `allOrders` | Kernel |
| Executions agree with the decision-tree definitions | `returns`, `correct`, `sumPaths`, `maxPaths` | Kernel |
| Both witness bounds, optimal worst case 26 | `fast`, `short`, `bestWorst` | Kernel |
| Soundness of the lower checker for any bytes | `result_sound`, `verified` | Kernel |
| The 11-key certificate passes | `replay11` | One `native_decide` |
| Exact constrained optimum, strict separation | `minConstrained`, `strictGap`, `knuth11`, `knuthAll` | Depend on `replay11` |

The separate C++ study also gives the exact unrestricted optimum and minimality of eleven as a counterexample size. These stronger statements are outside this Lean proof. Lean proves existence of suitable decision trees. It makes no claim about the executable implementation of the C++ sorter.

## Reproduce

Run from this directory with Lean 4.35.0, `leanc`, Python 3 and a C++20 compiler supporting `unsigned __int128`. The scripts use Lean's standard library and build in a temporary directory.

```sh
python3 -BS verify.py
python3 -BS verify.py --full
```

The first command checks the kernel proofs, audits dependencies and exercises a small lower certificate, including malformed cases. Only the second command builds and checks the large lower certificate and the final theorem. Allow several GiB of temporary storage and RAM. The large binary and its Base64 representation are disposable. The run prints the SHA-256 of the binary for comparison and prints the axiom dependencies of the results.

The observed 11-key input contained 8,657,390 nonterminal claims (including capacity-only claims) in 2,039,990,728 bytes. Its SHA-256 was `279796ebaa7a289ca0725bb84cd7ca34f5cd6e5ed7b455f7513cecfc7af8a319`. No hash equality is used in the proof.

The compiler, native runtime and locally compiled Lean modules are in the trust boundary for the single [native evaluation](https://lean-lang.org/doc/reference/latest/Axioms/). The generated proof imports the certificate via ordinary string literals. Neither the search executable nor an external validation result is linked into Lean. The expected lower bound is a value checked by the theorem. Editing it in the input cannot establish an unsupported bound.

## Why the certificate covers every strategy

* [Orders.lean](Orders.lean) inserts a new label at each possible rank. Its list has factorial size and pairwise distinguishable rows. An additional distinguishable order would exceed the verified capacity of the witness, proving coverage. [Execution.lean](Execution.lean) connects validity and cost to executing each tree on each input.
* [Eleven.lean](Eleven.lean) gives each subproblem a smaller set of keys. To follow one answer, a link must justify every fact supplied to the child, using only existing comparisons and transitivity through the new answer. Every vertex with a possibly unresolved comparison must survive. A checked inverse handles renaming and the link may reverse the whole order.
* [emit.py](emit.py) proposes the links and splits for 961 and 925 nonterminal states. Each application of `combine` checks its own obligations with `decide +kernel`. The existence proofs account for both incoming paths even when a child theorem is used twice.
* [Lower.lean](Lower.lean) uses a second kind of node. A claim for a shape gives a capacity w and a lower bound c for sorting exactly w distinguishable inputs within height h. One split suffices to bound capacity from above. If the bound is attained, both child capacities must be attained whenever they sum to w. This avoids trusting any count of linear extensions.
* A positive cost claim must cover **every** remaining unordered comparison. If either child has more inputs than its remaining leaf capacity, that split is impossible. Otherwise charge w and both child bounds, taking the stronger of the binary-tree bound and any applicable certified child cost. [Bounds.lean](Bounds.lean) proves both universal bounds. The proof handles reversed queries, redundant comparisons and empty branches.
* [Checker.lean](Checker.lean) checks a stream of such nodes. References can only obtain an already certified claim or the trivial terminal claim. The induction is over the finite stream, independently of any memoization policy. [emit.cpp](emit.cpp) uses the older search hints to propose the graph. [Encoding.lean](Encoding.lean) decodes Base64 and states exactly what is required of the final node.

The certificate format is local to this proof. A record has a 28-byte header and a sequence of 32-byte pairs of links. A capacity-only record uses one split. A positive-cost record lists all unresolved pairs in increasing order of the larger index, then the smaller. No symmetry reduction is trusted in this final enumeration.
