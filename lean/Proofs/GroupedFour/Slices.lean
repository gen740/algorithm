import Proofs.GroupedFour.Blocks
import Proofs.GroupedFour.Eliminate

namespace W4Review

open BigOperators Module Submodule

private def vertexMask (i : Vertex) : Mask := ![1, 2, 4, 8] i
private def edgeMask (e : Edge) : Mask := ![12, 10, 6, 9, 5, 3] e
private def opposite (e : Edge) : Edge := ![5, 4, 3, 2, 1, 0] e

private theorem vertexDegree : ∀ i, degree (vertexMask i) = 1 := by decide +kernel
private theorem edgeDegree : ∀ e, degree (edgeMask e) = 2 := by decide +kernel
private theorem opposite_invol : ∀ e, opposite (opposite e) = e := by decide +kernel

private theorem partition_edges_left : ∀ e f : Edge,
    partition (edgeMask e) (edgeMask f) 0 ↔ e = opposite f := by decide +kernel
private theorem partition_edges_right : ∀ e f : Edge,
    partition (edgeMask e) (edgeMask f) 0 ↔ f = opposite e := by decide +kernel

variable {F : Type} [Field F]

private theorem cross_vertex_edge_slice (i : Vertex) (e : Edge) (j : Vertex) :
    (crossLinear (Pi.single j 1 : V F)) i e =
      if partition (vertexMask i) (edgeMask e) (vertexMask j) then 1 else 0 := by
  fin_cases i <;> fin_cases e <;> fin_cases j <;> rfl

private theorem cross_edge_vertex_slice (i : Vertex) (e : Edge) (j : Vertex) :
    (crossLinear (Pi.single j 1 : V F)) i e =
      if partition (edgeMask e) (vertexMask i) (vertexMask j) then 1 else 0 := by
  fin_cases i <;> fin_cases e <;> fin_cases j <;> rfl

private theorem hollow_edge_slice (i j : Vertex) (e : Edge) :
    (hollowLinear (Pi.single e 1 : E F)) i j =
      if partition (vertexMask i) (vertexMask j) (edgeMask e) then 1 else 0 := by
  fin_cases i <;> fin_cases j <;> fin_cases e <;> rfl

private theorem range_le_of_single {ι A : Type} [Fintype ι] [DecidableEq ι]
    [AddCommGroup A] [Module F A] (f : (ι → F) →ₗ[F] A) (U : Submodule F A)
    (h : ∀ i, f (Pi.single i 1) ∈ U) : f.range ≤ U := by
  rw [LinearMap.range_le_iff_comap, ← top_le_iff, ← (Pi.basisFun F ι).span_eq, Submodule.span_le]
  rintro _ ⟨i, rfl⟩
  simpa only [SetLike.mem_coe, Submodule.mem_comap, Pi.basisFun_apply] using h i

private theorem weight_sum {I : Type} (s : Finset I) (a b c : I → F) :
    ∑ t : ↥s, c t * (a t * b t) = ∑ t ∈ s, a t * b t * c t := by
  rw [Finset.sum_subtype s (fun _ => Iff.rfl)]
  exact Finset.sum_congr rfl fun _ _ => by ring

private theorem weight_sum_flip {I : Type} (s : Finset I) (a b c : I → F) :
    ∑ t : ↥s, c t * (b t * a t) = ∑ t ∈ s, a t * b t * c t := by
  simpa only [mul_comm (b _) (a _)] using weight_sum s a b c

/-- The slices of the restricted tensor contain the three required spaces. -/
theorem slices {I : Type} {s : Finset I} {a b c : I → Mask → F}
    (h : Matches s a b c low low low) :
    ∃ (l r : ↥s → E F) (x y : ↥s → V F),
      Required (Submodule.span F (Set.range fun i => block (l i) (r i) (x i) (y i))) := by
  let l (t : ↥s) e := a t (edgeMask e)
  let r (t : ↥s) e := b t (edgeMask e)
  let x (t : ↥s) i := a t (vertexMask i)
  let y (t : ↥s) i := b t (vertexMask i)
  refine ⟨l, r, x, y, ?_⟩
  let U := Submodule.span F (Set.range fun t => block (l t) (r t) (x t) (y t))
  change Required U
  let sl (k : Mask) : Block F := ∑ t : ↥s, c t k • block (l t) (r t) (x t) (y t)
  have hsl (k : Mask) : sl k ∈ U :=
    Submodule.sum_mem _ fun t _ => U.smul_mem _ (Submodule.subset_span ⟨t, rfl⟩)
  have evZ (k : Mask) (hk : low k) (e f : Edge) :
      (sl k).1 e f = if partition (edgeMask e) (edgeMask f) k then 1 else 0 := by
    have h₁ : low (edgeMask e) := by simp [low, edgeDegree]
    have h₂ : low (edgeMask f) := by simp [low, edgeDegree]
    have h₃ : 4 ≤ degree (edgeMask e) + degree (edgeMask f) + degree k := by
      simp [edgeDegree]
    simp only [sl, Prod.fst_sum, Prod.smul_fst, block, Matrix.sum_apply,
      Matrix.smul_apply, smul_eq_mul, Matrix.vecMulVec_apply, l, r]
    rw [weight_sum s (fun t => a t (edgeMask e)) (fun t => b t (edgeMask f)) (fun t => c t k)]
    exact h _ _ _ h₁ h₂ hk h₃
  have evM₁ (k : Mask) (hk : low k) (hk' : 1 ≤ degree k) (i : Vertex) (e : Edge) :
      (sl k).2.1.1 i e = if partition (vertexMask i) (edgeMask e) k then 1 else 0 := by
    have h₁ : low (vertexMask i) := by simp [low, vertexDegree]
    have h₂ : low (edgeMask e) := by simp [low, edgeDegree]
    have h₃ : 4 ≤ degree (vertexMask i) + degree (edgeMask e) + degree k := by
      simp only [vertexDegree, edgeDegree]
      omega
    simp only [sl, Prod.fst_sum, Prod.snd_sum, Prod.smul_fst, Prod.smul_snd, block,
      Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Matrix.vecMulVec_apply, x, r]
    rw [weight_sum s (fun t => a t (vertexMask i)) (fun t => b t (edgeMask e)) (fun t => c t k)]
    exact h _ _ _ h₁ h₂ hk h₃
  have evM₂ (k : Mask) (hk : low k) (hk' : 1 ≤ degree k) (i : Vertex) (e : Edge) :
      (sl k).2.1.2 i e = if partition (edgeMask e) (vertexMask i) k then 1 else 0 := by
    have h₁ : low (edgeMask e) := by simp [low, edgeDegree]
    have h₂ : low (vertexMask i) := by simp [low, vertexDegree]
    have h₃ : 4 ≤ degree (edgeMask e) + degree (vertexMask i) + degree k := by
      simp only [vertexDegree, edgeDegree]
      omega
    simp only [sl, Prod.fst_sum, Prod.snd_sum, Prod.smul_fst, Prod.smul_snd, block,
      Matrix.sum_apply, Matrix.smul_apply, smul_eq_mul, Matrix.vecMulVec_apply, y, l]
    rw [weight_sum_flip s (fun t => a t (edgeMask e)) (fun t => b t (vertexMask i))
      (fun t => c t k)]
    exact h _ _ _ h₁ h₂ hk h₃
  have evH (k : Mask) (hk : low k) (hk' : 2 ≤ degree k) (i j : Vertex) :
      (sl k).2.2 i j = if partition (vertexMask i) (vertexMask j) k then 1 else 0 := by
    have h₁ (i : Vertex) : low (vertexMask i) := by simp [low, vertexDegree]
    have h₃ : 4 ≤ degree (vertexMask i) + degree (vertexMask j) + degree k := by
      simp only [vertexDegree]
      omega
    simp only [sl, Prod.snd_sum, Prod.smul_snd, block, Matrix.sum_apply,
      Matrix.smul_apply, smul_eq_mul, Matrix.vecMulVec_apply, x, y]
    rw [weight_sum s (fun t => a t (vertexMask i)) (fun t => b t (vertexMask j))
      (fun t => c t k)]
    exact h _ _ _ (h₁ i) (h₁ j) hk h₃
  have Zvanish (k : Mask) (hk : low k) (hk' : 1 ≤ degree k) : (sl k).1 = 0 := by
    ext e f
    rw [evZ k hk, ite_eq_right, Matrix.zero_apply]
    intro hp
    have ht := total _ _ _ hp
    simp only [edgeDegree] at ht
    omega
  have perm : (sl 0).1 ∈ proj U := mem_proj.mpr ⟨(sl 0).2, hsl 0⟩
  have low0 : low 0 := by unfold low; decide
  have lowV (i) : low (vertexMask i) := by simp [low, vertexDegree]
  have lowE (e) : low (edgeMask e) := by simp [low, edgeDegree]
  have posV (i) : 1 ≤ degree (vertexMask i) := by simp [vertexDegree]
  have posE (e) : 1 ≤ degree (edgeMask e) := by simp [edgeDegree]
  have twoE (e) : 2 ≤ degree (edgeMask e) := by simp [edgeDegree]
  constructor
  · intro S hS
    apply top_unique
    rw [← (Pi.basisFun F Edge).span_eq, Submodule.span_le]
    rintro _ ⟨j, rfl⟩
    have hj := hS _ perm (opposite j)
    have heq : (fun i => (sl 0).1 i (opposite j)) = Pi.single j 1 := by
      funext i
      simp [evZ _ low0, partition_edges_left, opposite_invol, Pi.single_apply]
    rw [heq] at hj
    simpa only [SetLike.mem_coe, Pi.basisFun_apply] using hj
  · intro S hS
    apply top_unique
    rw [← (Pi.basisFun F Edge).span_eq, Submodule.span_le]
    rintro _ ⟨i, rfl⟩
    have hi := hS _ perm (opposite i)
    have heq : (fun j => (sl 0).1 (opposite i) j) = Pi.single i 1 := by
      funext j
      simp [evZ _ low0, partition_edges_right, opposite_invol, Pi.single_apply]
    rw [heq] at hi
    simpa only [SetLike.mem_coe, Pi.basisFun_apply] using hi
  · apply range_le_of_single
    intro j
    let k := vertexMask j
    have h₁ : (sl k).2.1.1 = crossLinear (Pi.single j 1 : V F) := by
      ext i e
      rw [evM₁ _ (lowV j) (posV j), cross_vertex_edge_slice]
    have h₂ : (sl k).2.1.2 = crossLinear (Pi.single j 1 : V F) := by
      ext i e
      rw [evM₂ _ (lowV j) (posV j), cross_edge_vertex_slice]
    have heq : sl k = (0, diagCross (Pi.single j 1 : V F), (sl k).2.2) :=
      Prod.ext (Zvanish _ (lowV j) (posV j)) (Prod.ext (Prod.ext h₁ h₂) rfl)
    refine mem_proj.mpr ⟨(sl k).2.2, mem_rest.mpr ?_⟩
    rw [← heq]
    exact hsl k
  · apply range_le_of_single
    intro e
    let k := edgeMask e
    have h₁ : (sl k).2.1.1 = 0 := by
      ext i f
      rw [evM₁ _ (lowE e) (posE e), ite_eq_right, Matrix.zero_apply]
      intro hp
      have ht := total _ _ _ hp
      simp only [edgeDegree, vertexDegree] at ht
      omega
    have h₂ : (sl k).2.1.2 = 0 := by
      ext i f
      rw [evM₂ _ (lowE e) (posE e), ite_eq_right, Matrix.zero_apply]
      intro hp
      have ht := total _ _ _ hp
      simp only [edgeDegree, vertexDegree] at ht
      omega
    have hh : (sl k).2.2 = hollowLinear (Pi.single e 1 : E F) := by
      ext i j
      rw [evH _ (lowE e) (twoE e), hollow_edge_slice]
    have heq : sl k = (0, 0, hollowLinear (Pi.single e 1 : E F)) :=
      Prod.ext (Zvanish _ (lowE e) (posE e)) (Prod.ext (Prod.ext h₁ h₂) hh)
    apply mem_rest.mpr
    apply mem_rest.mpr
    rw [← heq]
    exact hsl k

end W4Review
