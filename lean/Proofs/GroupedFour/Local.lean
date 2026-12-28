import Proofs.GroupedFour.Blocks
namespace W4Review
open Submodule Module
noncomputable section
variable {F I : Type} [Field F]

theorem common_line {A : Type} [AddCommGroup A] [Module F A] [FiniteDimensional F A]
    {S : Submodule F A} (hd : finrank F S ≤ 1) {v : A} (hv : v ∈ S) (hn : v ≠ 0) :
    S = F ∙ v := by
  have hl : F ∙ v ≤ S := span_le.mpr (Set.singleton_subset_iff.mpr hv)
  exact (eq_of_le_of_finrank_eq hl
    (le_antisymm (finrank_mono hl) (by rw [finrank_span_singleton hn]; exact hd))).symm

theorem hollow_columns_zero {S : Submodule F (V F)} (hd : finrank F S ≤ 1)
    (w : E F) (h : ∀ j, (fun i => hollow w i j) ∈ S) : hollow w = 0 := by
  by_contra hn
  obtain ⟨i,j,hij⟩ : ∃ i j, hollow w i j ≠ 0 := by
    by_contra! ht
    exact hn (Matrix.ext ht)
  let v := fun k => hollow w k j
  have hv : v ≠ 0 := fun e => hij (congrFun e i)
  have hi := h i
  rw [common_line hd (h j) hv] at hi
  obtain ⟨a,ha⟩ := mem_span_singleton.mp hi
  have := congrFun ha j
  simp [hollow_symm w j i] at this
  exact hij this.symm

theorem outer_support (x : I → V F) (t : I → E F) (ht : ∀ i, t i ≠ 0)
    (S : Submodule F (M F)) (hd : finrank F S ≤ 1)
    (h : ∀ i, Matrix.vecMulVec (x i) (t i) ∈ S) :
    ∃ L : Submodule F (V F), finrank F L ≤ 1 ∧ ∀ i, x i ∈ L := by
  by_cases hx : ∃ i, x i ≠ 0
  · obtain ⟨p,hp⟩ := hx
    obtain ⟨j,hj⟩ := Function.ne_iff.mp hp
    obtain ⟨e,he⟩ := Function.ne_iff.mp (ht p)
    have hn : Matrix.vecMulVec (x p) (t p) ≠ 0 :=
      fun hz => mul_ne_zero (show x p j ≠ 0 from hj) (show t p e ≠ 0 from he)
        (congrArg (fun q => q j e) hz)
    refine ⟨F ∙ x p, (finrank_span_singleton hp).le, fun i => ?_⟩
    have hi := h i
    rw [common_line hd (h p) hn] at hi
    obtain ⟨a,ha⟩ := mem_span_singleton.mp hi
    obtain ⟨f,hf⟩ := Function.ne_iff.mp (ht i)
    refine mem_span_singleton.mpr ⟨a * t p f / t i f, ?_⟩
    ext k
    change a * t p f / t i f * x p k = x i k
    have hh : a * (x p k * t p f) = x i k * t i f := congrArg (fun q => q k f) ha
    rw [div_mul_eq_mul_div, div_eq_iff (show t i f ≠ 0 from hf), ← hh]
    ring
  · push Not at hx
    exact ⟨⊥, by simp, by simp [hx]⟩

def shift (e : Edge) (u : V F) (j : Vertex) : Block F →ₗ[F] V F where
  toFun z i := z.2.2 i j - u i * z.2.1.2 j e
  map_add' z z' := by ext i; simp; ring
  map_smul' a z := by ext i; simp; ring

theorem local_left (s t : I → E F) (x y : I → V F)
    (U : Submodule F (Block F))
    (hU : U = span F (Set.range fun i => block (s i) (t i) (x i) (y i)))
    (ht : ∀ i, t i ≠ 0)
    (hd : finrank F (proj (rest U)) ≤ 1)
    (hz : finrank F (proj U) ≤ 1)
    (hh : rest (rest U) ≤ LinearMap.range (hollowLinear (F := F))) :
    rest (rest U) = ⊥ := by
  classical
  have gen (i : I) : block (s i) (t i) (x i) (y i) ∈ U := by
    rw [hU]; exact subset_span (Set.mem_range_self _)
  have corr : ∃ (e : Edge) (u : V F), ∀ i,
      Matrix.vecMulVec (x i - s i e • u) (t i) ∈ proj (proj (rest U)) := by
    by_cases hs : ∃ i, s i ≠ 0
    · obtain ⟨p,hp⟩ := hs
      obtain ⟨e,he⟩ := Function.ne_iff.mp hp
      obtain ⟨f,hf⟩ := Function.ne_iff.mp (ht p)
      simp only [Pi.zero_apply] at he hf
      let z := Matrix.vecMulVec (s p) (t p)
      have hn : z ≠ 0 := fun h => mul_ne_zero he hf (congrArg (fun q => q e f) h)
      have hzp : z ∈ proj U := mem_proj.mpr ⟨_,gen p⟩
      refine ⟨e, (s p e)⁻¹ • x p, fun i => ?_⟩
      have hi : Matrix.vecMulVec (s i) (t i) ∈ proj U := mem_proj.mpr ⟨_,gen i⟩
      rw [common_line hz hzp hn] at hi
      obtain ⟨a,ha⟩ := mem_span_singleton.mp hi
      have hm := U.sub_mem (gen i) (U.smul_mem a (gen p))
      unfold z at ha
      simp only [block, Prod.smul_mk, Prod.mk_sub_mk, ← ha, sub_self] at hm
      have eq : Matrix.vecMulVec (x i - s i e • (s p e)⁻¹ • x p) (t i) =
          Matrix.vecMulVec (x i) (t i) - a • Matrix.vecMulVec (x p) (t p) := by
        ext j k
        have hk : a * (s p e * t p k) = s i e * t i k := congrArg (fun q => q e k) ha
        simp only [Matrix.vecMulVec_apply, Pi.sub_apply, Pi.smul_apply, smul_eq_mul,
          Matrix.sub_apply, Matrix.smul_apply]
        have hinv := inv_mul_cancel₀ he
        grind
      rw [eq]
      exact mem_proj.mpr ⟨_,mem_proj.mpr ⟨_,mem_rest.mpr hm⟩⟩
    · push Not at hs
      refine ⟨0, 0, fun i => ?_⟩
      have hm := gen i
      simp [block, hs] at hm
      simp only [smul_zero, sub_zero]
      exact mem_proj.mpr ⟨_,mem_proj.mpr ⟨_,mem_rest.mpr hm⟩⟩
  obtain ⟨e,u,hu⟩ := corr
  obtain ⟨S,dS,hS⟩ := outer_support _ t ht _ ((finrank_map_le _ _).trans hd) hu
  have all (j : Vertex) : U ≤ S.comap (shift e u j) := by
    rw [hU]
    apply span_le.mpr
    rintro _ ⟨i,rfl⟩
    apply mem_comap.mpr
    convert S.smul_mem (y i j) (hS i) using 1
    ext k
    simp [shift, block, Matrix.vecMulVec_apply]
    ring
  apply eq_bot_iff.mpr
  intro h hm
  obtain ⟨w,rfl⟩ := hh hm
  change hollow w = 0
  apply hollow_columns_zero dS
  intro j
  have hj := all j (mem_rest.mp (mem_rest.mp hm))
  change (fun i => hollow w i j - u i * (0 : F)) ∈ S at hj
  simpa using hj

def row11 (j : Vertex) : Block F →ₗ[F] V F where
  toFun z := z.2.2 j
  map_add' _ _ := rfl
  map_smul' _ _ := rfl

theorem local_right (s t : I → E F) (x y : I → V F)
    (U : Submodule F (Block F))
    (hU : U = span F (Set.range fun i => block (s i) (t i) (x i) (y i)))
    (hs : ∀ i, s i ≠ 0) (ht : ∀ i, t i = 0)
    (hd : finrank F (proj (rest U)) ≤ 1)
    (hh : rest (rest U) ≤ LinearMap.range (hollowLinear (F := F))) :
    rest (rest U) = ⊥ := by
  let f := LinearMap.snd F (M F) (M F)
  have h (i : I) : Matrix.vecMulVec (y i) (s i) ∈ (proj (rest U)).map f := by
    have hi : block (s i) (t i) (x i) (y i) ∈ U := by
      rw [hU]; exact subset_span (Set.mem_range_self _)
    simp [block, ht] at hi
    exact ⟨(Matrix.vecMulVec (x i) 0,_),mem_proj.mpr ⟨_,mem_rest.mpr hi⟩,rfl⟩
  obtain ⟨S,dS,hS⟩ := outer_support y s hs _ ((finrank_map_le _ _).trans hd) h
  have all (j : Vertex) : U ≤ S.comap (row11 j) := by
    rw [hU]
    apply span_le.mpr
    rintro _ ⟨i,rfl⟩
    exact S.smul_mem (x i j) (hS i)
  apply eq_bot_iff.mpr
  intro h hm
  obtain ⟨w,rfl⟩ := hh hm
  change hollow w = 0
  apply hollow_columns_zero dS
  intro j
  rw [show (fun i => hollow w i j) = hollow w j from funext fun i => hollow_symm w i j]
  exact all j (mem_rest.mp (mem_rest.mp hm))
end
end W4Review
