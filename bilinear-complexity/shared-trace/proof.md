# Exact ordinary rank of matrix products sharing their half-trace

[Problem and examples](README.md) · [Exact coefficient check](check.py)

The lower bound uses the cyclic symmetry of the slices and the arrangement of hyperplanes defined by the first factors. At a vertex minimizing a dimension difference, one line suffices to count the roots of all relevant block determinants.

## Theorem

Let m≥1, H the trace-zero 2×2 matrices, V=K⊕Hᵐ and d=3m. Write x=(a,X₁,…,Xₘ), y=(b,Y₁,…,Yₘ), z=(c,Z₁,…,Zₘ) and Mᵢ(x)=aI+Xᵢ. Put τ(M)=tr(M)/2. For nonzero weights μᵢ, define

    T(x,y,z) = Σ μᵢ τ(Mᵢ(x) Mᵢ(y) Mᵢ(z)) + λabc,
    κ = λ + Σ μᵢ.

For K=Q, R or C the ordinary tensor rank is

    6m+1   if κ ≠ −3Σ μᵢ,
    6m     if κ = −3Σ μᵢ.

In particular μᵢ=κ=1 means λ=1−m and gives 6m+1, including 19 for m=3. If instead λ is held at −1 while all μᵢ=1, the same rank holds for positive integral m. This concerns ordinary rank, with independent linear forms on the three ports. No border-rank claim is made.

For the upper bound apply Strassen separately to each product. Its trace-times-trace product gives 4ab I in each output and the other six terms give MN−4ab I. In T the trace contributions and the correction sum to (κ+3Σμᵢ)abc. Thus six products per block and at most one shared product suffice. All constructions are over the field of definition. It suffices to prove the lower bound over C.

## 1. Slice facts

Pair the output with z using the nondegenerate form ac+Σμᵢτ(XᵢZᵢ). With e the scalar unit and jᵢ(M)=μᵢτ(M)e+(M−τ(M)I)ᵢ, the slice map is

    Lₓ y = Σ jᵢ(Mᵢ(x)Mᵢ(y)) + λab e.

The tensor is cyclic. It is concise even if κ=0: testing each trace-free input block gives jᵢ(Mᵢ(x)Yᵢ), which can vanish identically only if Mᵢ(x)=0.

Write hᵢ=τ(Xᵢ²), qᵢ=a²−hᵢ and q₀=κa²−Σμᵢ hᵢ. For a=1 let s be the number of vanishing qᵢ and δ the indicator of q₀=0. Then

    rank Lₓ = d+1−s−δ.

Indeed, with Cᵢ(Y)=(XᵢY−YXᵢ)/2 the kernel equations are Yᵢ=−bXᵢ+Fᵢ, (I+Cᵢ)Fᵢ=0 and bq₀=0. Each Fᵢ is orthogonal to Xᵢ for τ(XY). Its space has dimension one exactly for hᵢ=1 and zero otherwise, by diagonalizing Xᵢ or using nilpotence for hᵢ=0. At a singular block choose Xᵢ=diag(1,−1) by conjugation, so Fᵢ is a multiple of E₂₁.

For a direction v=(0,V₁,…,Vₘ) with p nonzero blocks,

    rank Lᵥ = 2p+2 if any Vᵢ is invertible,
    rank Lᵥ ≥ 2p otherwise.

The nonzero commutator blocks each have rank two by the centralizer of a nonscalar 2×2 matrix. For an invertible Vᵢ, pairing its trace-free output with Vᵢ forces b=0 in the kernel. The scalar equation then gives one additional independent constraint since Vᵢ itself commutes with Vᵢ and μᵢτ(Vᵢ²)≠0.

## 2. Vertex defect and the only possible equality case

Suppose T is a sum of 2d products αᵣ⊗βᵣ⊗γᵣ, padding if necessary. A vertex x on a=1 is a point where d of the vanishing α's restrict independently to the direction space a=0. Such a vertex exists: choose a basis of restrictions by conciseness, then solve the affine equations. Write D(x) for all indexed vanishing α's, j(x)=|D(x)|−d, and define the defect

    b(x)=s(x)−j(x).

There are d−j active indices. The affine slice rank gives b(x)≥1−δ≥0. A vertex with zero defect therefore has δ=1 and the active terms give exactly the slice rank. Their β's and γ's are separately independent.

**Zero defect with s>0 is impossible.** Put F=ker Lₓ. It is spanned by w=(1,−X₁,…,−Xₘ) and the s single-block vectors fᵢ=E₂₁. The restriction T(V,F,V) has third-port rank d+1 and first-port rank at most d−s. To check this, let v=(b,V₁,…,Vₘ), put pᵢ=Mᵢ(v)e₂ in singular blocks and Δⱼ=Vⱼ−bXⱼ elsewhere. Then

    Lᵥ fᵢ = jᵢ(pᵢ e₁ᵀ),
    Lᵥ w = Σ_singular jᵢ(2pᵢ e₂ᵀ) + Σ_invertible jⱼ(Δⱼ(I−Xⱼ)).

The omitted scalar is bq₀=0 at x. These 2s+3(m−s)=d−s parameters vary independently already at b=0. Here e₁ and e₂ are the standard columns of K². The first set of blocks supplies the whole center and every singular block. Each remaining block supplies all three trace-free coordinates because (I−Xⱼ)⁻¹ has nonzero trace, so Δⱼ(I−Xⱼ) cannot be a nonzero scalar.

All active β's kill F by independence of the active γ's. Only the d+s terms in D remain. Their α's span dimension d. Their columns β|F ⊗ γ span dimension at least d+1: discard columns with β|F=0, then contract at a generic point of F nonvanishing on every surviving β. The resulting γ's span the entire third port. The first flattening of the restricted tensor is the product of the α column matrix and the transpose of the restricted column matrix. Sylvester gives rank at least d+(d+1)−(d+s)=d+1−s, a contradiction.

**Zero defect with s=0 requires κ=−3Σμᵢ.** In this case exactly d indices A are active and d indices D vanish at x. The common kernel on the other two ports is the line of w=(1,−X₁,…,−Xₘ). This follows from the kernel equations, or from (I+Xᵢ)(I−Xᵢ)=qᵢ I and q₀=0. At w the common kernel is the line of x, again with slice rank d.

The β's and γ's of A kill w. Thus the slices at w on the other ports use only D and require every term there, with the lists of α,β,γ on D separately independent. From T(·,x,w)=T(·,w,x)=0 and independence of the α's of D, the β's and γ's of D kill x. Applying the same argument at x on the other ports shows that all three lists of A are independent and nonvanishing at x. Then T(w,x,·)=0 forces the α's of A to kill w. Interchanging A and D gives the reverse conclusions. In particular x=w is impossible.

On V/⟨w⟩ normalize all three factors of each A term to take value one at x, retaining the weights in an invertible diagonal matrix W. Cyclicity gives the same slice matrix

    H = A₂ W A₃ᵀ = A₃ W A₁ᵀ = A₁ W A₂ᵀ

in one common quotient basis, where the Aᵢ are invertible column matrices. Thus P=HH⁻ᵀ cycles the three lists and P³=I. On the complement a=0, H splits by blocks. In block i it represents μᵢτ(((I+Cᵢ)Y)Z). As Cᵢ is skew-adjoint, P is similar there to (I−Cᵢ)(I+Cᵢ)⁻¹. Cubing gives 3Cᵢ+Cᵢ³=0. The identity Cᵢ³=hᵢCᵢ follows from Xᵢ²=hᵢI. Thus either Xᵢ=0 or hᵢ=−3, since a trace-zero matrix commuting with every trace-zero matrix is zero.

If Xᵢ=0 then P is the identity on this dual block for both A and D (use w in place of x). The three normalized forms of each term agree on Hᵢ. The restriction to Hᵢ³ would be symmetric, although it is the nonzero alternating form μᵢτ(XYZ). Thus every hᵢ=−3 and q₀=0 gives the claimed exceptional coefficient. At any such zero-defect vertex both groups contain exactly d genuine nonzero terms by the rank-d slices at x and w. Hence a decomposition padded from fewer than 2d terms cannot have zero defect, even for the exceptional coefficient.

## 3. A direction lemma

Let A be a finite list of linear forms spanning the dual of a positive-dimensional vector space U. Let B be any list of nonzero linear forms on U. Assume |A|−|B|<dim U. Count multiplicities, ignoring zero forms. Then some line obtained by killing dim U−1 independent members of A has at least as many nonzero B evaluations as nonzero A evaluations.

Proof by induction. In dimension one the count inequality is immediate. If every projective direction of A occurs at least as often in B, any such line works. Otherwise choose an A direction of strictly larger multiplicity than in B, restrict to its kernel, and discard zero restrictions. The difference |A|−|B| decreases by at least one while the dimension drops by one. The spanning property persists. Apply induction and lift the independent equations by adjoining the chosen form.

## 4. A positive minimum defect is impossible

Suppose all vertices have positive defect. Choose x minimizing b(x). On the d-dimensional direction space take A to be the restrictions in D(x), ignoring zero restrictions, and B the s differentials of the block quadratics qᵢ vanishing at x. These are nonzero since hᵢ=1 there and the trace pairing is nonsingular. We have

    |A|−|B| ≤ d+j(x)−s(x) = d−b(x) < d.

Take the direction v of the lemma and let k be the number of nonzero evaluations on A. Since A spans, k≥1. At least k initially singular block polynomials have nonzero derivative on the line x+tv. Let f count the block polynomials identically zero on the line. Thus f≤s(x)−k.

The number of identically vanishing α's on the line is exactly d+j(x)−k, including any padding. At every finite root t of any nonconstant α the point y=x+tv is a vertex: the d−1 independent equations from the lemma are fixed, and the newly vanishing form evaluates nontrivially on v. The number of nonconstant α's vanishing there is therefore

    j(y)−j(x)+k ≤ s(y)−s(x)+k ≤ s(y)−f.

The first inequality is precisely minimality of b(x). The last expression counts the nonidentically-zero block polynomials vanishing there. Summing over all these distinct points, including x, counts each nonconstant linear coefficient exactly once. Each nonidentically-zero block polynomial can pay at most its degree. Thus

    rank Lᵥ ≤ #{r : αᵣ(v)≠0} ≤ Σ_{qᵢ not identically zero} deg_t qᵢ(x+tv).

Only the p nonzero blocks of v can contribute, each at most two. If any is invertible, 2p is too small for rank 2p+2. Otherwise each quadratic coefficient −τ(Vᵢ²) vanishes, and p is too small for rank at least 2p. This contradiction finishes the proof.

In particular every 6m-term expression has a zero-defect vertex, forcing the exceptional weight and all 6m terms to be nonzero. Together with the upper constructions this proves both cases of the theorem.

## Reproduction and scope

Run `python3 -B check.py` in this directory. The script uses rational arithmetic and the basis I, diag(1,−1), E₁₂, E₂₁ in each block with a shared I coordinate. It reconstructs the desired trace tensor independently from matrix entries, and checks every ordered coefficient against the six explicit Strassen terms per block plus the optional central term. Tests cover standard and exceptional weights for m=1 through 6 and additional signed and fractional cases. These finite checks test the construction only. The lower bound above is a mathematical proof, independently reviewed and not formalized in Lean. No claim of bibliographic priority is made.
