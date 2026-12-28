# Scaled Reflect at 1,024 complex points

The transform is the unnormalized positive-exponent DFT in natural order.
The [archived circuit](hybrid.slp) uses the same 21,838 real operations
as [Reflect short](../reflect-fft/reflect/README.md). Rescaling replaces
1,320 fused multiply-adds with signed additions.

| Circuit | Signed additions | FMA | FMA costs one | FMA costs two | Depth |
|---|---:|---:|---:|---:|---:|
| Reflect short | 3,238 | 18,600 | 21,838 | 40,438 | 28 |
| Scaled Reflect | 4,558 | 17,280 | 21,838 | 39,118 | 28 |

Signs, routing, fanout and input-independent constants are free.
The 3.26% reduction in conventional FLOPs is relative to short.
The [separate FLOP search](../../discoveries/transforms/README.md)
reaches 33,064 in that metric. Rounding can change. No runtime, stability
or priority claim is made.

## Construction

We adapted the separate search's per-call scaling idea to individual wires.
Write h = √2. For an operation X + cY with signed operands, suppose the
stored values are h^s X and h^t Y. Storing the result at exponent u gives
coefficients h^(u−s) and c h^(u−t) on the stored operands. Choose u = s
to leave the first coefficient at one. If c = h^k, choosing u = t−k
instead permits an operand swap. When both coefficients are one, a
signed addition suffices.

The greedy search proposes a swap at one gate, propagates scale changes
through its consumers and requires zero output exponents. It combines
disjoint profitable changes in reverse gate order. The six accepted
passes cost 39,781, 39,425, 39,260, 39,136, 39,122 and 39,118 FLOPs.
The checker rebuilds the stream byte for byte and verifies all 4,194,304
real matrix entries by [integer arithmetic](../reflect-fft/reflect/matrix.py).

## Why scaling cannot beat 21,838 here

Allow arbitrary ordering and any linear combination of two available
real wires per operation. Require each nonzero intermediate to be proportional
to an input or a wire of Reflect short. Even with free rescaling, every one
of the 21,838 non-input directions is necessary under this restriction.

1. Reduce coefficients at a primitive 1,024th root modulo 998244353.
   The checker verifies the root order and every needed inverse. Project
   onto five coordinates with a fixed seed. Exact dependent triples have
   vanishing three-row minors, so they remain dependent. Extra dependencies
   from projection can only make the relaxed search more powerful.
2. Normalize by the third coordinate. All 23,886 points are distinct in
   the resulting plane. For each non-input pivot, group earlier points by
   slope, including verticals. Every relevant collinear triple appears at
   its largest index. Filter with two more minors and allow all three
   choices of which direction to generate from the other two.
3. Forbid each non-input direction in turn, using one bit per experiment.
   Start with the directions still produced by the original circuit.
   Restore a missing direction whenever some allowed pair is available,
   keeping the forbidden direction absent. At the fixed point, every
   experiment lacks at least one required output. Thus even the relaxed
   rules cannot omit a direction. Each gate supplies at most one.

A shorter binary linear circuit would need a new direction. The check
leaves the unrestricted FFT minimum open.

## Reproduce

Run from this directory with Python 3.13 or later, assertions enabled,
and a C++17 compiler. The two checks are independent.

```sh
python3 -B rescale.py
c++ -std=c++17 -O3 lines.cpp -o lines
python3 -B directions.py
```

Expected stream SHA-256 is
`58c3acd53b1bd01d262694e78343546a93aac6c27c1c4d94911ef15a300814ac`.
The deletion check ends with `essential 21838`.
