import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.LinearAlgebra.DFinsupp
import Mathlib.LinearAlgebra.Dimension.Constructions
import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas
import Mathlib.Data.Finset.Lattice.Union

open scoped BigOperators
open Matrix Module Submodule

namespace W4Review.Component

variable {F I m n : Type*} [Field F]

/-- The span of the vectors whose indices lie in a finite set. -/
def spanOn (F : Type*) {I V : Type*} [Field F] [AddCommGroup V] [Module F V]
    (v : I → V) (s : Finset I) : Submodule F V :=
  s.sup (fun i => F ∙ v i)

theorem mem_spanOn {V : Type*} [AddCommGroup V] [Module F V]
    {v : I → V} {s : Finset I} {i : I} (hi : i ∈ s) : v i ∈ spanOn F v s :=
  (Finset.le_sup (f := fun i => F ∙ v i) hi) (Submodule.mem_span_singleton_self _)

theorem spanOn_mono {V : Type*} [AddCommGroup V] [Module F V] {v : I → V}
    {s t : Finset I} (h : s ⊆ t) : spanOn F v s ≤ spanOn F v t :=
  Finset.sup_mono h

/-- Add the coordinates of a product of subspaces. -/
noncomputable def sumMap {W : Type*} [AddCommGroup W] [Module F W] [Fintype I]
    (S : I → Submodule F W) : (∀ i, S i) →ₗ[F] W where
  toFun x := ∑ i, (x i : W)
  map_add' x y := by simp [Finset.sum_add_distrib]
  map_smul' a x := by simp [Finset.smul_sum]

theorem sumMap_range {W : Type*} [AddCommGroup W] [Module F W] [Fintype I]
    (S : I → Submodule F W) : LinearMap.range (sumMap S) = ⨆ i, S i := by
  classical
  ext z
  have heq : (⨆ i ∈ (Finset.univ : Finset I), S i) = ⨆ i, S i := by simp
  rw [LinearMap.mem_range, ← heq, Submodule.mem_iSup_finset_iff_exists_sum]
  rfl

private theorem loss_mono {W : Type*} [AddCommGroup W] [Module F W] [FiniteDimensional F W]
    [Fintype I] (S T : I → Submodule F W) (h : ∀ i, S i ≤ T i) :
    finrank F (⨆ i, T i : Submodule F W) + ∑ i, finrank F (S i) ≤
      finrank F (⨆ i, S i : Submodule F W) + ∑ i, finrank F (T i) := by
  let f : (sumMap S).ker →ₗ[F] (sumMap T).ker :=
    ((LinearMap.pi fun i => (Submodule.inclusion (h i)).comp (LinearMap.proj i)).comp
        (sumMap S).ker.subtype).codRestrict _ (fun x => by
      change ∑ i, ((x.1 i : S i) : W) = 0
      exact x.2)
  have hf : Function.Injective f := by
    intro x y heq
    apply Subtype.ext
    funext i
    exact Subtype.ext (congrArg (fun z : (sumMap T).ker => (z.1 i : W)) heq)
  have hdim := LinearMap.finrank_le_finrank_of_injective hf
  have hS := (sumMap S).finrank_range_add_finrank_ker
  have hT := (sumMap T).finrank_range_add_finrank_ker
  rw [sumMap_range, Module.finrank_pi_fintype] at hS hT
  omega

/-- Sylvester's inequality for arbitrary finite-dimensional vector spaces. -/
private theorem sylvester {V W Z : Type*} [AddCommGroup V] [AddCommGroup W] [AddCommGroup Z]
    [Module F V] [Module F W] [Module F Z] [FiniteDimensional F V] [FiniteDimensional F W]
    (f : W →ₗ[F] Z) (g : V →ₗ[F] W) :
    finrank F f.range + finrank F g.range ≤ finrank F (f.comp g).range + finrank F W := by
  have hker : finrank F (f.comp g).ker ≤ finrank F f.ker + finrank F g.ker := by
    have H := g.lift_rank_comap_le f.ker
    simp only [← Submodule.finrank_eq_rank, Cardinal.lift_natCast] at H
    exact_mod_cast H
  have hf := f.finrank_range_add_finrank_ker
  have hg := g.finrank_range_add_finrank_ker
  have hfg := (f.comp g).finrank_range_add_finrank_ker
  omega

/-- A matrix with columns in (S) and rows in (T) lies in those supports under linear combinations. -/
def supported (S : Submodule F (m → F)) (T : Submodule F (n → F)) :
    Submodule F (Matrix m n F) where
  carrier := {M | (∀ j, M.col j ∈ S) ∧ ∀ i, M.row i ∈ T}
  zero_mem' := ⟨fun _ => S.zero_mem, fun _ => T.zero_mem⟩
  add_mem' h₁ h₂ := ⟨fun j => S.add_mem (h₁.1 j) (h₂.1 j),
    fun i => T.add_mem (h₁.2 i) (h₂.2 i)⟩
  smul_mem' a _ h := ⟨fun j => S.smul_mem a (h.1 j), fun i => T.smul_mem a (h.2 i)⟩

theorem outer_supported {S : Submodule F (m → F)} {T : Submodule F (n → F)}
    {x : m → F} {y : n → F} (hx : x ∈ S) (hy : y ∈ T) :
    vecMulVec x y ∈ supported S T := by
  refine ⟨fun j => ?_, fun i => ?_⟩
  · have h : (vecMulVec x y).col j = y j • x := by
      ext i
      exact mul_comm _ _
    rw [h]
    exact S.smul_mem _ hx
  · have h : (vecMulVec x y).row i = x i • y := rfl
    rw [h]
    exact T.smul_mem _ hy

theorem spanOn_supported (l : I → m → F) (r : I → n → F) (s : Finset I) :
    spanOn F (fun i => vecMulVec (l i) (r i)) s ≤ supported (spanOn F l s) (spanOn F r s) := by
  apply Finset.sup_le
  intro i hi
  exact (Submodule.span_singleton_le_iff_mem _ _).mpr
    (outer_supported (mem_spanOn hi) (mem_spanOn hi))

/-- Each factor of a nonzero outer product belongs to its corresponding matrix support. -/
theorem factors_mem_of_supported {S : Submodule F (m → F)} {T : Submodule F (n → F)}
    {x : m → F} {y : n → F} (hnz : vecMulVec x y ≠ 0)
    (h : vecMulVec x y ∈ supported S T) : x ∈ S ∧ y ∈ T := by
  have hx : x ≠ 0 := fun hx => hnz (by ext i j; change x i * y j = 0; simp [hx])
  have hy : y ≠ 0 := fun hy => hnz (by ext i j; change x i * y j = 0; simp [hy])
  obtain ⟨i, hi⟩ : ∃ i, x i ≠ 0 := by simpa [funext_iff] using hx
  obtain ⟨j, hj⟩ : ∃ j, y j ≠ 0 := by simpa [funext_iff] using hy
  have hcol : (vecMulVec x y).col j = y j • x := by ext i; exact mul_comm _ _
  have hrow : (vecMulVec x y).row i = x i • y := rfl
  constructor
  · have hc := S.smul_mem (y j)⁻¹ (h.1 j)
    rwa [hcol, smul_smul, inv_mul_cancel₀ hj, one_smul] at hc
  · have hr := T.smul_mem (x i)⁻¹ (h.2 i)
    rwa [hrow, smul_smul, inv_mul_cancel₀ hi, one_smul] at hr

/-- Passing to the common column and row supports when adding matrices. -/
theorem merge_support_loss [Fintype I] [Fintype m] [Fintype n]
    (L : I → Submodule F (m → F)) (R : I → Submodule F (n → F))
    (T : I → Matrix m n F) (h : ∀ i, T i ∈ supported (L i) (R i)) :
    finrank F (⨆ i, L i : Submodule F (m → F)) +
      finrank F (⨆ i, R i : Submodule F (n → F)) + ∑ i, (T i).rank ≤
      (∑ i, finrank F (L i)) + (∑ i, finrank F (R i)) + (∑ i, T i).rank := by
  classical
  let stacked : Matrix (I × m) n F := fun i j => T i.1 i.2 j
  let rows (i : I) := Submodule.span F (Set.range (T i).row)
  have hrows : ∀ i, rows i ≤ R i := fun i => Submodule.span_le.mpr
    (by rintro _ ⟨j, rfl⟩; exact (h i).2 j)
  have hsrows : Submodule.span F (Set.range stacked.row) = ⨆ i, rows i := by
    apply le_antisymm
    · apply Submodule.span_le.mpr
      rintro _ ⟨⟨i,j⟩, rfl⟩
      exact le_iSup rows i (Submodule.subset_span ⟨j, rfl⟩)
    · apply iSup_le
      intro i
      apply Submodule.span_le.mpr
      rintro _ ⟨j, rfl⟩
      exact Submodule.subset_span ⟨(i,j), rfl⟩
  let g : (n → F) →ₗ[F] ∀ i, L i := LinearMap.pi fun i =>
    (T i).mulVecLin.codRestrict (L i) (by
      intro x
      have hl : LinearMap.range (T i).mulVecLin ≤ L i := by
        rw [Matrix.range_mulVecLin, Submodule.span_le]
        rintro _ ⟨j, rfl⟩
        exact (h i).1 j
      exact hl (LinearMap.mem_range_self _ _))
  have hker : g.ker = stacked.mulVecLin.ker := by
    ext x
    simp only [LinearMap.mem_ker]
    constructor
    · intro hg
      funext ij
      exact congrArg (fun y : ∀ i, L i => (y ij.1 : m → F) ij.2) hg
    · intro hx
      funext i
      apply Subtype.ext
      funext j
      exact congrFun hx (i,j)
  have hgrank : finrank F g.range = finrank F (⨆ i, rows i : Submodule F (n → F)) := by
    have hg := g.finrank_range_add_finrank_ker
    have hs := stacked.mulVecLin.finrank_range_add_finrank_ker
    rw [hker] at hg
    change stacked.rank + _ = _ at hs
    rw [Matrix.rank_eq_finrank_span_row, hsrows] at hs
    omega
  have hcomp : (sumMap L).comp g = (∑ i, T i).mulVecLin := by
    apply LinearMap.ext
    intro x
    funext j
    change (∑ i, (T i).mulVec x) j = ((∑ i, T i).mulVec x) j
    rw [Matrix.sum_mulVec]
  have hd := sylvester (sumMap L) g
  rw [sumMap_range, hgrank, hcomp, Module.finrank_pi_fintype] at hd
  change _ ≤ (∑ i, T i).rank + _ at hd
  have hrank i : finrank F (rows i) = (T i).rank := (Matrix.rank_eq_finrank_span_row _).symm
  have hloss := loss_mono rows R hrows
  simp only [hrank] at hloss
  omega

section Partition

variable [Fintype m] [Fintype n]

/-- Dimension is additive over a finite direct sum of subspaces. -/
theorem finrank_sup_eq_sum {V : Type*} [AddCommGroup V] [Module F V]
    [FiniteDimensional F V] {P : Finset I} {S : I → Submodule F V} (h : P.SupIndep S) :
    finrank F (P.sup S : Submodule F V) = ∑ i ∈ P, finrank F (S i) := by
  classical
  induction P using Finset.induction_on with
  | empty => simp
  | insert i P hi ih =>
    have hd := h (Finset.subset_insert _ _) (Finset.mem_insert_self _ _) hi
    have ht := ih (h.subset (Finset.subset_insert _ _))
    rw [Finset.sup_insert, Finset.sum_insert hi, ← ht,
      ← Submodule.finrank_sup_add_finrank_inf_eq, hd.eq_bot, finrank_bot, add_zero]

private theorem matrix_rank_pos {A : Matrix m n F} (hA : A ≠ 0) : 0 < A.rank := by
  rw [Matrix.rank_eq_finrank_span_cols]
  refine Submodule.one_le_finrank_iff.mpr ?_
  intro h
  apply hA
  ext i j
  have hz : A.col j ∈ Submodule.span F (Set.range A.col) := Submodule.subset_span ⟨j, rfl⟩
  rw [h] at hz
  have hz' : A.col j = 0 := by simpa using hz
  exact congrFun hz' i

private theorem spanOn_insert {V : Type*} [AddCommGroup V] [Module F V]
    [DecidableEq I] (v : I → V) (i : I) (s : Finset I) :
    spanOn F v (insert i s) = F ∙ v i ⊔ spanOn F v s :=
  Finset.sup_insert

theorem spanOn_biUnion {V : Type*} [AddCommGroup V] [Module F V]
    [DecidableEq I] (v : I → V) (P : Finset (Finset I)) :
    spanOn F v (P.biUnion id) = P.sup (spanOn F v) :=
  Finset.sup_biUnion _ _

private theorem iSup_subtype_eq_sup {V : Type*} [AddCommGroup V] [Module F V]
    (S : I → Submodule F V) (P : Finset I) :
    (⨆ i : P, S i) = P.sup S := by
  rw [Finset.sup_eq_iSup]
  exact iSup_subtype

private theorem cover_insert {P J : Finset (Finset I)} [DecidableEq I] {s : Finset I}
    (hP : P.biUnion id = s) (hJ : J ⊆ P) (i : I) :
    (insert (insert i (J.biUnion id)) (P \ J)).biUnion id = insert i s := by
  ext x
  simp only [Finset.mem_biUnion, Finset.mem_insert, id_eq, Finset.mem_sdiff, ← hP]
  constructor
  · rintro ⟨q, rfl | ⟨hp, _⟩, hx⟩
    · rcases Finset.mem_insert.mp hx with hx | hx
      · exact Or.inl hx
      · obtain ⟨b,hb,hx⟩ := Finset.mem_biUnion.mp hx
        exact Or.inr ⟨b,hJ hb,hx⟩
    · exact Or.inr ⟨q,hp,hx⟩
  · rintro (rfl | ⟨p,hp,hx⟩)
    · exact ⟨insert x (J.biUnion id), Or.inl rfl, Finset.mem_insert_self _ _⟩
    · by_cases hj : p ∈ J
      · exact ⟨insert i (J.biUnion id), Or.inl rfl,
          Finset.mem_insert_of_mem (Finset.mem_biUnion.mpr ⟨p,hj,hx⟩)⟩
      · exact ⟨p, Or.inr ⟨hp,hj⟩, hx⟩

/-- Partition a family of nonzero rank-one matrices into independent spans with the
    claimed bound on the sum of the two support dimensions. -/
theorem exists_partition [DecidableEq I] (s : Finset I) (l : I → m → F) (r : I → n → F)
    (hnz : ∀ i ∈ s, vecMulVec (l i) (r i) ≠ 0) :
    ∃ P : Finset (Finset I), P.biUnion id = s ∧ (∀ p ∈ P, p.Nonempty) ∧
      P.SupIndep (spanOn F (fun i => vecMulVec (l i) (r i))) ∧
      ∀ p ∈ P, finrank F (spanOn F l p) + finrank F (spanOn F r p) ≤
        finrank F (spanOn F (fun i => vecMulVec (l i) (r i)) p) + 1 := by
  classical
  let z : I → Matrix m n F := fun i => vecMulVec (l i) (r i)
  let Z := spanOn F z
  let L := spanOn F l
  let R := spanOn F r
  change ∃ P : Finset (Finset I), P.biUnion id = s ∧ (∀ p ∈ P, p.Nonempty) ∧
    P.SupIndep Z ∧ ∀ p ∈ P, finrank F (L p) + finrank F (R p) ≤ finrank F (Z p) + 1
  induction s using Finset.induction_on with
  | empty => exact ⟨∅, by simp, by simp, Finset.supIndep_empty _, by simp⟩
  | insert i s hi ih =>
    obtain ⟨P,hcover,hne,hind,hcap⟩ := ih (fun j hj => hnz j (Finset.mem_insert_of_mem hj))
    have hzi : z i ≠ 0 := hnz i (Finset.mem_insert_self _ _)
    by_cases hmem : z i ∈ P.sup Z
    · rw [Finset.sup_eq_iSup, Submodule.mem_iSup_finset_iff_exists_sum] at hmem
      obtain ⟨μ,hμ⟩ := hmem
      let J := P.filter (fun p => (μ p : Matrix m n F) ≠ 0)
      have hJ : J ⊆ P := Finset.filter_subset _ _
      have hsum : ∑ p ∈ J, (μ p : Matrix m n F) = z i := by
        rw [← hμ]
        apply Finset.sum_subset hJ
        intro p hp hnot
        simpa [J,hp] using hnot
      let Q := P \ J
      let C := insert i (J.biUnion id)
      have hCQ : (insert C Q).biUnion id = insert i s := cover_insert hcover hJ _
      have hCZ : Z C = J.sup Z := by
        change spanOn F z (insert i (J.biUnion id)) = J.sup Z
        rw [spanOn_insert, spanOn_biUnion, sup_eq_right]
        apply (Submodule.span_singleton_le_iff_mem _ _).mpr
        rw [← hsum]
        exact Submodule.sum_mem _ fun p hp => (Finset.le_sup (f := Z) hp) (μ p).2
      have hsupports : z i ∈ supported (J.sup L) (J.sup R) := by
        rw [← hsum]
        apply Submodule.sum_mem
        intro p hp
        have hs := spanOn_supported l r p (μ p).2
        exact ⟨fun j => (Finset.le_sup (f := L) hp) (hs.1 j),
          fun j => (Finset.le_sup (f := R) hp) (hs.2 j)⟩
      obtain ⟨hleft,hright⟩ := factors_mem_of_supported hzi hsupports
      have hCL : L C = J.sup L := by
        change spanOn F l (insert i (J.biUnion id)) = J.sup L
        rw [spanOn_insert, spanOn_biUnion, sup_eq_right, Submodule.span_singleton_le_iff_mem]
        exact hleft
      have hCR : R C = J.sup R := by
        change spanOn F r (insert i (J.biUnion id)) = J.sup R
        rw [spanOn_insert, spanOn_biUnion, sup_eq_right, Submodule.span_singleton_le_iff_mem]
        exact hright
      have hbound := merge_support_loss (I := J) (fun p => L p) (fun p => R p)
        (fun p => (μ p : Matrix m n F)) (fun p => spanOn_supported l r p (μ p).2)
      rw [iSup_subtype_eq_sup L, iSup_subtype_eq_sup R] at hbound
      change _ + _ + (∑ p ∈ J.attach, (μ p : Matrix m n F).rank) ≤
        (∑ p ∈ J.attach, finrank F (L p)) + (∑ p ∈ J.attach, finrank F (R p)) +
          (∑ p ∈ J.attach, (μ p : Matrix m n F)).rank at hbound
      rw [Finset.sum_attach J (fun p => (μ p : Matrix m n F).rank),
        Finset.sum_attach J (fun p => finrank F (L p)),
        Finset.sum_attach J (fun p => finrank F (R p)),
        Finset.sum_attach J (fun p => (μ p : Matrix m n F)), hsum] at hbound
      have hr : (z i).rank ≤ 1 := Matrix.rank_vecMulVec_le _ _
      have hpos : ∀ p ∈ J, 1 ≤ (μ p : Matrix m n F).rank := fun p hp =>
        matrix_rank_pos ((Finset.mem_filter.mp hp).2)
      have hrs : J.card ≤ ∑ p ∈ J, (μ p : Matrix m n F).rank := by
        calc J.card = ∑ _p ∈ J, (1 : ℕ) := by simp
          _ ≤ _ := Finset.sum_le_sum hpos
      have hcs := Finset.sum_le_sum (fun p hp => hcap p (hJ hp))
      rw [Finset.sum_add_distrib, Finset.sum_add_distrib] at hcs
      rw [show (∑ _p ∈ J, (1 : ℕ)) = J.card by simp] at hcs
      have hds : finrank F (J.sup Z : Submodule F (Matrix m n F)) = ∑ p ∈ J, finrank F (Z p) :=
        finrank_sup_eq_sum (hind.subset hJ)
      have hCcap : finrank F (L C) + finrank F (R C) ≤ finrank F (Z C) + 1 := by
        rw [hCL,hCR,hCZ,hds]
        omega
      have hQ : Q ⊆ P := Finset.sdiff_subset
      have hd : Disjoint (Z C) (Q.sup Z) := by
        rw [hCZ]
        exact hind.disjoint_sup_sup hJ hQ disjoint_sdiff_self_right
      refine ⟨insert C Q, hCQ, ?_, (hind.subset hQ).insert hd, ?_⟩
      · intro p hp
        obtain rfl | hp := Finset.mem_insert.mp hp
        · exact ⟨i, Finset.mem_insert_self _ _⟩
        · exact hne p (hQ hp)
      · intro p hp
        obtain rfl | hp := Finset.mem_insert.mp hp
        · exact hCcap
        · exact hcap p (hQ hp)
    · let C : Finset I := {i}
      have hs : (insert C P).biUnion id = insert i s := by
        simpa [C] using cover_insert (J := ∅) hcover (Finset.empty_subset _) i
      have hd : Disjoint (Z C) (P.sup Z) := by
        change Disjoint (({i} : Finset I).sup (fun j => F ∙ z j)) (P.sup Z)
        rw [Finset.sup_singleton, disjoint_comm]
        exact Submodule.disjoint_span_singleton_of_notMem hmem
      refine ⟨insert C P, hs, ?_, hind.insert hd, ?_⟩
      · intro p hp
        obtain rfl | hp := Finset.mem_insert.mp hp
        · exact ⟨i, Finset.mem_singleton_self _⟩
        · exact hne p hp
      · intro p hp
        obtain rfl | hp := Finset.mem_insert.mp hp
        · have hL : finrank F (L C) ≤ 1 := by
            change finrank F ((({i} : Finset I).sup
              (fun j => F ∙ l j)) : Submodule F (m → F)) ≤ 1
            rw [Finset.sup_singleton]
            simpa using (finrank_span_le_card (R := F) ({l i} : Set (m → F)))
          have hR : finrank F (R C) ≤ 1 := by
            change finrank F ((({i} : Finset I).sup
              (fun j => F ∙ r j)) : Submodule F (n → F)) ≤ 1
            rw [Finset.sup_singleton]
            simpa using (finrank_span_le_card (R := F) ({r i} : Set (n → F)))
          have hZ : 0 < finrank F (Z C) := by
            apply Submodule.one_le_finrank_iff.mpr
            intro hz
            have ht : z i ∈ Z C := mem_spanOn (Finset.mem_singleton_self i)
            rw [hz] at ht
            exact hzi (by simpa using ht)
          omega
        · exact hcap p hp

end Partition
end W4Review.Component
