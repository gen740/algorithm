import Proofs.GroupedFour.Local
namespace W4Review
open Module Submodule
variable {F I : Type} [Field F]

theorem zero_wing (s t : I → E F) (x y : I → V F)
    (U : Submodule F (Block F))
    (hU : U = span F (Set.range fun i => block (s i) (t i) (x i) (y i)))
    (hs : ∀ i, s i = 0) (ht : ∀ i, t i = 0) :
    proj (rest U) = ⊥ ∧ (rest (rest U) ≤ LinearMap.range (hollowLinear (F := F)) →
      rest (rest U) = ⊥) := by
  have hz (i : I) : block (s i) (t i) (x i) (y i) =
      (0,0,Matrix.vecMulVec (x i) (y i)) := by
    have e (v : V F) : Matrix.vecMulVec v (0 : E F) = 0 := by
      ext j k
      exact mul_zero _
    simp [block, hs, ht, e]
  constructor
  · let g := (LinearMap.fst F (Pair F) (H F)).comp (LinearMap.snd F (Z F) (Pair F × H F))
    have hle : U ≤ g.ker := by
      rw [hU]
      apply span_le.mpr
      rintro _ ⟨i,rfl⟩
      dsimp only
      rw [hz]
      exact LinearMap.mem_ker.mpr rfl
    apply eq_bot_iff.mpr
    intro m hm
    obtain ⟨w,hw⟩ := mem_proj.mp hm
    exact LinearMap.mem_ker.mp (hle (mem_rest.mp hw))
  · intro hh
    have hu : U = ⊥ := by
      apply eq_bot_iff.mpr
      rw [hU]
      apply span_le.mpr
      rintro _ ⟨i,rfl⟩
      dsimp only
      have hi : block (s i) (t i) (x i) (y i) ∈ U := by
        rw [hU]; exact subset_span (Set.mem_range_self _)
      rw [hz] at hi ⊢
      obtain ⟨w,hw⟩ := hh (mem_rest.mpr (mem_rest.mpr hi))
      have hw0 := hollow_of_outer_eq_zero w (x i) (y i) fun j k =>
        congrArg (fun q => q j k) hw
      rw [← hw, hw0, map_zero]
      exact zero_mem _
    apply eq_bot_iff.mpr
    intro z hz'
    rw [hu] at hz'
    have eq : ((0,0,z) : Block F) = 0 := (Submodule.mem_bot F).mp (mem_rest.mp (mem_rest.mp hz'))
    exact (Submodule.mem_bot F).mpr (congrArg (fun b => b.2.2) eq)
end W4Review
