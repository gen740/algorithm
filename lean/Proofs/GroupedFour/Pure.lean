import Proofs.GroupedFour.Groups
import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas

namespace W4Review

open Module Submodule

variable {F I : Type} [Field F]

private theorem cross_eq_outer (z x : V F) (t : E F)
    (h : crossLinear z = Matrix.vecMulVec x t) : z = 0 := by
  by_cases hz : z = 0
  · exact hz
  by_cases ht : t = 0
  · have hzero : Matrix.vecMulVec x t = 0 := by
      ext i j
      simp [Matrix.vecMulVec_apply, ht]
    have hmap : crossLinear z = crossLinear (0 : V F) := by rw [h, hzero, map_zero]
    exact crossLinear_injective hmap
  have hr : ∀ a ∈ (F ∙ z), ∀ i, cross a i ∈ (F ∙ t) := by
    intro a ha i
    obtain ⟨u, rfl⟩ := Submodule.mem_span_singleton.mp ha
    have heq : cross (u • z) i = (u * x i) • t := by
      funext e
      change (crossLinear (u • z)) i e = (u * x i) * t e
      rw [map_smul, h, Matrix.smul_apply, Matrix.vecMulVec_apply, smul_eq_mul, mul_assoc]
    rw [heq]
    exact Submodule.smul_mem _ _ (Submodule.mem_span_singleton_self t)
  have hcap := capacity_bound (F ∙ z) (F ∙ t) hr
  rw [finrank_span_singleton hz, finrank_span_singleton ht] at hcap
  exact ((by decide : ¬ 1 ≤ W4Hand.capacity 1) hcap).elim

/-- Two one-sided families cannot both have four independent mixed images
inside an eight-dimensional space containing the diagonal mixed slices. -/
theorem no_pure (s t : I → E F) (x y : I → V F) (P Q : Finset I)
    (ht : ∀ i ∈ P, t i = 0) (hs : ∀ i ∈ Q, s i = 0) (K : Submodule F (Pair F))
    (hD : LinearMap.range (diagCross (F := F)) ≤ K) (hk : finrank F K ≤ 8)
    (hp : proj (rest (family s t x y P)) ≤ K)
    (hq : proj (rest (family s t x y Q)) ≤ K) :
    ¬ (4 ≤ finrank F (proj (rest (family s t x y P))) ∧
      4 ≤ finrank F (proj (rest (family s t x y Q)))) := by
  intro ⟨hp4, hq4⟩
  let A := proj (rest (family s t x y P))
  let D := LinearMap.range (diagCross (F := F))
  let middle : Block F →ₗ[F] Pair F :=
    (LinearMap.fst F (Pair F) (H F)).comp (LinearMap.snd F (Z F) (Pair F × H F))
  let left : Block F →ₗ[F] M F := (LinearMap.fst F (M F) (M F)).comp middle
  have half : family s t x y P ≤ left.ker := by
    apply Submodule.span_le.mpr
    rintro _ ⟨i, rfl⟩
    rw [SetLike.mem_coe, LinearMap.mem_ker]
    change Matrix.vecMulVec (x i) (t i) = 0
    ext j k
    simp [Matrix.vecMulVec_apply, ht i i.property]
  have leftA {p : Pair F} (hp : p ∈ A) : p.1 = 0 := by
    obtain ⟨H', hH⟩ := mem_proj.mp hp
    exact LinearMap.mem_ker.mp (half (mem_rest.mp hH))
  have hdimD : finrank F D = 4 := by
    have hInj : Function.Injective (diagCross (F := F)) := by
      intro a b hab
      exact crossLinear_injective (congrArg Prod.fst hab)
    change finrank F (LinearMap.range (diagCross (F := F))) = 4
    rw [LinearMap.finrank_range_of_inj hInj, Module.finrank_fintype_fun_eq_card, Fintype.card_fin]
  have hdj : Disjoint A D := Submodule.disjoint_def.mpr fun p hp hpD => by
    obtain ⟨v, rfl⟩ := hpD
    have hv := leftA hp
    change crossLinear v = 0 at hv
    have hz : v = 0 := crossLinear_injective (by rwa [map_zero])
    rw [hz, map_zero]
  have hsum : finrank F (A ⊔ D : Submodule F (Pair F)) = finrank F A + 4 := by
    have hr := Submodule.finrank_sup_add_finrank_inf_eq A D
    rwa [hdj.eq_bot, finrank_bot, add_zero, hdimD] at hr
  have hEq : A ⊔ D = K := Submodule.eq_of_le_of_finrank_le (sup_le hp hD) (by
    rw [hsum]
    exact hk.trans (Nat.add_le_add_right hp4 4))
  have leftK {p : Pair F} (hp : p ∈ K) : p.1 ∈ LinearMap.range (crossLinear (F := F)) := by
    rw [← hEq] at hp
    obtain ⟨pA, hA, _, ⟨v, rfl⟩, rfl⟩ := Submodule.mem_sup.mp hp
    refine ⟨v, ?_⟩
    change crossLinear v = pA.1 + crossLinear v
    rw [leftA hA, zero_add]
  have imageQ : family s t x y Q ≤ middle.ker := by
    apply Submodule.span_le.mpr
    rintro _ ⟨i, rfl⟩
    rw [SetLike.mem_coe, LinearMap.mem_ker]
    have hi : block (s i) (t i) (x i) (y i) ∈ family s t x y Q :=
      Submodule.subset_span ⟨i, rfl⟩
    have he : block (s i) (t i) (x i) (y i) =
        (0, (Matrix.vecMulVec (x i) (t i), 0), Matrix.vecMulVec (x i) (y i)) := by
      ext <;> simp [block, hs i i.property, Matrix.vecMulVec_apply]
    rw [he] at hi
    have hQ : (Matrix.vecMulVec (x i) (t i), 0) ∈ K :=
      hq (mem_proj.mpr ⟨_, mem_rest.mpr hi⟩)
    obtain ⟨v, hv⟩ := leftK hQ
    change crossLinear v = Matrix.vecMulVec (x i) (t i) at hv
    have hz := cross_eq_outer v (x i) (t i) hv
    have hzero : Matrix.vecMulVec (x i) (t i) = 0 := by
      rw [← hv]
      simp [hz]
    change middle (block (s i) (t i) (x i) (y i)) = 0
    rw [he]
    change (Matrix.vecMulVec (x i) (t i), (0 : M F)) = 0
    rw [hzero]
    rfl
  have hQbot : proj (rest (family s t x y Q)) ≤ ⊥ := by
    intro p h
    obtain ⟨H', hH⟩ := mem_proj.mp h
    have hz : p = 0 := LinearMap.mem_ker.mp (imageQ (mem_rest.mp hH))
    rw [hz]
    exact Submodule.zero_mem _
  rw [le_bot_iff.mp hQbot, finrank_bot] at hq4
  omega

end W4Review
