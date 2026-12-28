import Proofs.GroupedFour.Components
import Proofs.GroupedFour.Blocks

open scoped BigOperators
open Module Submodule

namespace W4Review

variable {F A B I : Type} [Field F] [AddCommGroup A] [Module F A]
  [AddCommGroup B] [Module F B]

/-- Projection to the first block preserves sums of subspaces. -/
theorem proj_iSup (G : I → Submodule F (A × B)) :
    proj (⨆ i, G i) = ⨆ i, proj (G i) := by
  simp only [proj, Submodule.map_iSup]

/-- A finite family of subspaces whose dimensions add to the dimension of the sum is direct. -/
theorem sumMap_injective_of_finrank [Fintype I] [FiniteDimensional F A]
    (G : I → Submodule F A)
    (hd : finrank F (⨆ i, G i : Submodule F A) = ∑ i, finrank F (G i)) :
    Function.Injective (Component.sumMap G) := by
  rw [← LinearMap.ker_eq_bot, ← Submodule.finrank_eq_zero]
  have h := (Component.sumMap G).finrank_range_add_finrank_ker
  rw [Component.sumMap_range, Module.finrank_pi_fintype, hd] at h
  omega

/-- Once the first projections form a direct sum, a relation in the first block
    already vanishes separately on each group. -/
theorem rest_iSup [Fintype I] [FiniteDimensional F A] [FiniteDimensional F B]
    (G : I → Submodule F (A × B))
    (hd : finrank F (proj (⨆ i, G i)) = ∑ i, finrank F (proj (G i))) :
    rest (⨆ i, G i) = ⨆ i, rest (G i) := by
  apply le_antisymm
  · intro z hz
    have hmem : (0,z) ∈ LinearMap.range (Component.sumMap G) := by
      rw [Component.sumMap_range]
      exact mem_rest.mp hz
    obtain ⟨y, hy⟩ := hmem
    let xf : ∀ i, proj (G i) := fun i =>
      ⟨(y i : A × B).1, mem_proj.mpr ⟨(y i : A × B).2, (y i).2⟩⟩
    have hf : Component.sumMap (fun i => proj (G i)) xf = 0 := by
      have hw := congrArg (LinearMap.fst F A B) hy
      change (LinearMap.fst F A B) (∑ i, (y i : A × B)) = 0 at hw
      rw [map_sum] at hw
      exact hw
    rw [proj_iSup] at hd
    have hinj := sumMap_injective_of_finrank (fun i => proj (G i)) hd
    have hx : xf = 0 := hinj (hf.trans (map_zero _).symm)
    have hyf (i : I) : (y i : A × B).1 = 0 :=
      congrArg (fun v : ∀ i, proj (G i) => (v i : A)) hx
    have hys (i : I) : (y i : A × B).2 ∈ rest (G i) := by
      rw [mem_rest, ← hyf i]
      exact (y i).2
    rw [← Component.sumMap_range]
    refine ⟨fun i => ⟨(y i : A × B).2, hys i⟩, ?_⟩
    have hw := congrArg (LinearMap.snd F A B) hy
    change (LinearMap.snd F A B) (∑ i, (y i : A × B)) = z at hw
    rw [map_sum] at hw
    exact hw
  · apply iSup_le
    intro i
    exact Submodule.comap_mono (le_iSup G i)

end W4Review
