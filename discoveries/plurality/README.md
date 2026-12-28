# Triple questions suffice at the lower bound for 4k+2 balls

For every integer **k ≥ 2**, the worst-case number of adaptive triple
queries for plurality among **4k+2 balls of three colours is 3k**, using the
lower bound of [Gerbner, Lenger and Vizer, Theorem 3(i)](https://arxiv.org/pdf/1708.05864#page=4).
Their interval rounds to [3k, 3k+1]. Both constructions here supply
the matching upper bound 3k. For the smaller program, see the
[eight representative construction](#a-second-construction-with-only-eight-representatives).
This is a computer-assisted
argument. We rely on the cited lower bound. We have not established priority.

Each query names three distinct balls. The answer partitions them into
equality classes. We must exhibit any ball of the unique largest class,
or report a tie when the largest class is not unique. A majority is not
required. The search here optimizes this decision. It does not establish
the number of queries to recover the whole partition.

## Certificate and execution

From this directory, run

```sh
python3 -BS check_plurality.py
python3 -BS check_weighted.py
python3 -BS check_eight.py
```

From this directory the public executable procedure is
`plurality_family.find(n, ask, plurality_family.read())`. The zero-based
oracle `ask(i,j,l)` returns 0 for all equal, 1 for only i=j, 2 for only
i=l, 3 for only j=l, 4 for all different. The result is an index or
`None`. For k=2 the verified six-query decision DAG in
[game-10-6.json.xz](queries/game-10-6.json.xz) covers 59,049 labelled
colourings. For larger k the procedure below uses the same
[535 finite programs](queries/weighted.json.xz) at all sizes. The
certificate check for these programs enumerates 1,040,040 cases.
The supplemental 3,750 executions on actual labelled balls are a test of
the implementation. The reduction below is what covers arbitrary sizes.

## Reduction for k ≥ 3

Name the colour of one reference ball X red. Pair 4k−4 of the remaining
balls arbitrarily and ask each pair together with X. This costs 2k−2
questions and leaves five fresh balls. Count all discovered red balls in
a number a, starting at one. Each pair gives one of three contributions.

* Two red balls add two to a.
* Two different non-red balls add one ball of each other colour.
* In every other case the non-red balls of the pair form a single
  component of mass one or two. Add any red ball in this pair to a.
  Keep one non-red representative and the mass of the component.

All component representatives have one of only two colours. A triple of
such representatives gives both of the latter two colours relative to
the first. Consequently any m components with m > 0 can be oriented
relative to one of them using ceil((m−1)/2) questions. Keep one reference
fixed and take the others in pairs. For a final singleton include X as
the third ball.

### When fewer than 2k−2 components remain

Process four fresh balls as two more pairs using X. There are now at
most 2k−1 components. Orient these in at most k−1 questions. Use one
question with X and a representative of the second colour to locate
the last fresh ball relative to all three colours. If there are no
components, a known non-red representative from a different-colour
pair works as well. If no such pair exists all but one ball are red.
Known contributions from different-colour pairs count equally toward
the two non-red colours. A non-red class with no active representative
cannot win strictly unless the last ball joins it, in which case that
last ball supplies a representative. The total is at most
(2k−2)+2+(k−1)+1 = 3k.

### When every pair left one component

Reserve the three heaviest components. Let t be how many of these
weigh two. The remaining 2k−5 components are odd in number. Orient
all of them relative to the first using k−3 questions. Let the two
resulting total masses be B ≥ C. Keep one ball on the heavier side,
choosing either side in a tie. Give that representative weight h=B−C
and X weight r=a−C. Subtracting C from all three colour totals preserves
each winning colour and every tie. All three reserved representatives
remain available. We now have five known representatives, of which
the four besides X are non-red, and five fresh balls.

The reduced instance permits negative r and zero h. Such weights are
used only to count the colours at a leaf. Each query still compares
three distinct actual balls. The winning colour always has an available
representative. In particular, the retained components have positive
mass. There is no need to reconstruct orientations of discarded balls.

### Finite family of weights

The three reserved masses and five fresh balls together weigh at most 11.
Apart from this contribution the red class has weight r, one non-red
class has h and the other has zero. Let H=min(h,12) and
R=max(−6, H+min(r−h,12)). Replacing (r,h) by (R,H) preserves winners
for every assignment, as seen in three steps.

1. If h > 12, reduce both h and r by h−12. The third class can have
   at most 11, so it cannot win or tie either before or after.
2. Cap the new red weight at H+12. When this changes it, red already
   wins strictly and continues to do so.
3. Raise any red weight below −6 to −6. Only the five fresh balls
   can add to red. Red still loses strictly.

For t=3, include all H from 0 to 12 and all R from −6 to H+12.
For t<3, all weight-two components have been reserved. The 2k−5
oriented components are singletons, so h is odd and at most 2k−5.
There are exactly 2k−2−t singletons in the original collection, each
accompanied by a red ball. Thus a=2k−1−t and r−h=a−B≥4−t. It suffices
to include H odd or equal to 12 and H+4−t ≤ R ≤ H+12.
This gives 325+77+70+63=535 cases.

### The last five questions

Label X with colour 0 and the first reserved component with colour 1.
Choose the colours of the other two reserved representatives and the
heavier-side representative arbitrarily in {1,2}. Choose each of the five
fresh colours in {0,1,2}. These 2³×3⁵=1,944 assignments per weight case
include every reachable arrangement up to colour relabelling. The
checker walks each deterministic program with the resulting answers,
checks all used indices and remappings, and recomputes the winning
class or tie from the ten original weights. It charges at most five
questions. Therefore the total is at most (2k−2)+(k−3)+5 = 3k.

## How it was found

A search over colour partitions on ten balls succeeded with six
questions. Forcing the same reference on the first three questions
failed at this budget. In the discovered policy the second pivot
sometimes became relevant on the third question. Compressing balls
known to agree gave nine and twelve questions for 14 and 18 balls.
A human-designed reduction then reserved five fresh balls and searched
for a bounded residual family. Keeping only one high-mass component
besides the oriented group failed in some four-question endgames.
Keeping three and allowing five questions succeeded. Algorithm design,
the initial triple vocabulary and the weight reduction were supplied
by hand. The endgame programs were obtained by exhaustive decision
search with a restricted policy language, then compiled and replayed.
A negative result of that search is not a lower bound.

To regenerate the universal finite table run `python3 -BS plurality_family.py`.
Use `python3 -BS compress_game.py 10 0 20000` for the separate ten-ball
base case. The solver and certificate checker are distinct. Extra fixed
instances have separate DAGs to cross-check the parametric solution.

## A second construction with only eight representatives

The separate ten-ball exception can be removed. The [shorter procedure](short_end.py)
uses the same prefix and the same easy branch as above. On the hard
branch it keeps **one** extra component and permits arbitrary queries on
the remaining eight representatives. Its [certificate](queries/eight.json.xz)
uses 25,808 bytes including the index. The universal result and its
query count are unchanged.

Let a be the known number of red balls and T the total non-red mass
among the 2k−2 active components. Compute J = 2a − T. Choose a component
of weight w before orienting any of the others.

1. If any singleton exists and J ≠ 0, reserve a singleton.
2. Otherwise reserve a component of weight two.

The second choice is always available when needed. If all components
were singletons, a would be 2k−1, T would be 2k−2 and J would be 2k.
If there are no singletons, J is 6−4k ≤ −2. Thus **w = 1 implies J ≠ 0
and w = 2 implies J is neither 2 nor 3**.

Orient the remaining 2k−3 components in k−2 questions. Write B ≥ C
for the two resulting masses. As before strip C balls from all three
colour counts to get r = a − C and h = B − C. Keep X, the reserved
component, one actual representative of the B side and the five fresh
balls. In order, their weights are r, w, h, 1, 1, 1, 1, 1. A strictly
winning colour always has a representative since the missing third
colour starts with residual weight zero. The unknown split has cancelled
out of the identity

    2r − w − h = 2(a − C) − w − (B − C) = 2a − T = J.

Set H = min(h, 8), R = max(−6, H + min(r−h, 8)). The argument for
the previous cap applies with 8 in place of 12. Only the reserved
component and the five fresh balls can now add to the third colour,
at most 7. At most 5 can add to red. This leaves exactly 342 triples
(R,w,H), allowing each w in {1,2}, H in [0,8] and R in [−6,H+8].

The new checker requires a correct four-question program for each of
these triples except (1,1,1), (3,2,2), (4,2,3). Each exception has H < 8
and −6 < R < H+8, so clipping cannot produce it from any other triple.
The scalar J would equal 0, 2, 3 respectively. All three violate the
selection rule. For all 339 remaining weights, give X colour 0 and the
reserved representative colour 1. An arbitrary choice of colour 1 or
2 for the B representative and three choices for each of five fresh
balls covers all worlds, including h = 0. There are 339×486 = 164,754
checks. The entire cost is at most (2k−2)+(k−2)+4 = 3k, also for k=2.

### What changed the initial negative conclusion

A first search always introduced two fresh balls with an old pivot
when it could. Retrying its failures with all 56 triples on eight
representatives recovered eleven distinct classes of terminal goals.
For example, weights (r,w,h) = (2,2,2) admit a four-question program
under the latter rule. For k=3, two singletons and two doubletons,
J=0. Keeping a singleton can leave (1,1,1), while keeping a doubleton
can leave (2,2,2). Hence both the choice of reserve and the freedom to
ask a different kind of question matter. We only use positive programs
for the bound. Failure of synthesis is never needed as a theorem.

The generator groups the 342 weight settings by the sets of permissible
winners on all 486 assignments. It found 163 different programs for
the 339 covered cases. It scanned 223,392 candidate questions in the
first stage and 2,024,344 in the fallback. Across all reserve choices
and orientations with 2, 4 or 6 components, it enumerates integer
linear forms xr+yw+zh with x in {1,2} and y,z in [−2,2]. The only one
constant within every such group has coefficients (2,−1,−1). The
excluded values follow from the unsuccessful weight triples. The proof
above checks that generalization for any k. This small retrospective
search reproduces a scalar relation noticed by the researcher. The
weight model, bounds on coefficients, fallback, orientation schedule
and reduction were supplied by hand. We do not credit them to the BNN.

From this directory `python3 -BS short_end.py` rebuilds the programs and
compares them to the stored result. Add `--write` to regenerate.
Use `short_end.find(n, ask, short_end.read())` with the same oracle.
Run `python3 -BS check_eight.py` here for an independent check of all finite branches and
an exhaustive run on ten actual balls. The older 535 programs are
preserved for a separate construction and comparison.

A separate attempt to derive a direct 22-ball policy without the weight
reduction was stopped after 1,199,467,848 candidate questions and
about 1,450 CPU seconds. The two reductions avoid that direct search.
The same restricted pivot search on 7, 9, 11, 13, 15, 17 and 19 balls
did not improve the corresponding odd-size upper bounds. Neither
statement is evidence of optimality for the rejected search targets.
