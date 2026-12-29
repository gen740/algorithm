# The question and earlier results

[Result and replay](README.md) · [Proof](proof.md) · [Archive-wide prior work](../../NOVELTY.md)

## What Knuth asked

Donald E. Knuth, [*The Art of Computer Programming*, Vol. 3, *Sorting and Searching*](https://www-cs-faculty.stanford.edu/~knuth/taocp.html), second edition (1998), §5.3.1, p. 193, last paragraph before the exercises, asks whether for some $n$ **every** sorting method minimizing the average must exceed the optimal worst-case comparison count $S(n)$ on some input.

The answer here is yes, with $n=11$. Equivalently this is a counterexample to the proposition that one can always attain both minima with the same tree. Knuth raised the possibility of a separation. He did not assert that simultaneous optimality holds.

## Distinguishing three questions

1. **How low can any binary tree go?** The coding bound on external path length uses only the leaf count. [OEIS A117627](https://oeis.org/A117627) tabulates that bound. At eleven keys it is 1,010,644,736. Pairwise comparisons have additional constraints.
2. **Can a comparison tree attain the coding bound?** Césari's 1968 thesis is credited with the positive results at nine and ten keys and an obstruction at seven. See Knuth and the historical discussion in AbouEisha et al. below. [Ľubor Kollár, *Optimal sorting of seven element sets* (1986)](https://doi.org/10.1007/BFb0016270) obtained the seven-key optimum. Failure to meet the coding bound does not by itself imply a tradeoff between mean and maximum.
3. **Can the same comparison tree minimize both costs?** [Hassan AbouEisha, Igor Chikalov and Mikhail Moshkov, *Decision trees with minimum average depth for sorting eight elements* (2016)](https://doi.org/10.1016/j.dam.2015.10.030) explicitly discuss Knuth's question. They obtain 620,160 for eight keys and show that every minimum-mean tree at seven and eight keys has minimum height. Combined with the tight coding bounds, this covers sizes through ten. The seven- and eight-key cases thus illustrate why the second question alone cannot settle the third.

## Method and subsequent reports

Dynamic programming over partial orders is established. [Micha Hofri, *Optimal Selection and Sorting via Dynamic Programming* (2013)](https://doi.org/10.1145/2444016.2493373) treats comparison costs for selection and sorting. The 2016 work uses sequential optimization of decision trees. The present computation combines exact excess over the binary-tree bound, height-constrained search, and a separate checker that verifies local inequalities for all comparison choices.

[Dominik Peters and Ariel D. Procaccia, *Preference Elicitation as Average-Case Sorting* (AAAI 2021), p. 2](https://cdn.aaai.org/ojs/16709/16709-13-20203-1-2-20210518.pdf#page=2) describe exact uniform average-case optima as known through ten alternatives. Results about the optimal worst-case comparison count alone, including [Stober and Weiß, *Lower Bounds for Sorting 16, 17, and 18 Elements*](https://arxiv.org/abs/2206.05597), address a different objective.

An independent [SoringP1 research log dated 8 November 2026](https://github.com/ottojung/soringp1/blob/c7b3475c0ca4dd7ba1e1e0227ba62bc6e8fb5dff/recovery/board/301/page-022.md#L636-L648) describes a height-constrained dynamic program for seven keys. Its [summary of simultaneous optimality](https://github.com/ottojung/soringp1/blob/c7b3475c0ca4dd7ba1e1e0227ba62bc6e8fb5dff/recovery/fronts/0363-s-optimal-tree-average-depth-gap.md#L54-L58) reports agreement through ten and treats the general question as open. This is a public research note. The eleven-key separation leaves its asymptotic questions open.

## Scope of the search

On 29 December 2026 we checked the references above, [Knuth's published corrections](https://www-cs-faculty.stanford.edu/~knuth/err3.textxt), and searches of papers, preprints and public code for optimal mean depth, external path length, simultaneous optimality and the eleven-key totals. We found no earlier report of this separation in those materials. This is a limited literature search. An earlier or independent result may exist. Please use the repository issues to suggest references.
