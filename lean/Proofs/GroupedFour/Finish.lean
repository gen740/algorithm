import Proofs.GroupedFour.Groups
import Proofs.GroupedFour.Four
import Proofs.GroupedFour.Zero

open scoped BigOperators
open Module Submodule

namespace W4Review

variable {F I : Type} [Field F]

private theorem family_le_fullFamily (s t : I → E F) (x y : I → V F)
    (p : Finset I) : family s t x y p ≤ fullFamily s t x y := by
  apply Submodule.span_le.mpr
  rintro _ ⟨i,rfl⟩
  exact Submodule.subset_span ⟨i,rfl⟩

/-- Apply the local obstructions after both groups of projections have split. -/
theorem finish {s t : I → E F} {x y : I → V F} (g : Grouping s t x y)
    (hrest : rest (fullFamily s t x y) =
      rest (family s t x y g.P) ⊔ rest (family s t x y g.Q) ⊔
        rest (family s t x y g.R) ⊔ ⨆ p : ↥g.J, rest (family s t x y p))
    (hh : rest (rest (fullFamily s t x y)) ≤ LinearMap.range (hollowLinear (F := F)))
    (hz : ∀ p : ↥g.J, finrank F (proj (family s t x y p)) = 1)
    (hp : finrank F (proj (rest (family s t x y g.P))) ≤ 1)
    (hq : finrank F (proj (rest (family s t x y g.Q))) ≤ 1)
    (hw : ∀ p : ↥g.J, finrank F (proj (rest (family s t x y p))) ≤ 1)
    (hd : finrank F (proj (rest (fullFamily s t x y))) =
      finrank F (proj (rest (family s t x y g.P))) +
        finrank F (proj (rest (family s t x y g.Q))) +
        ∑ p : ↥g.J, finrank F (proj (rest (family s t x y p)))) :
    rest (rest (fullFamily s t x y)) = ⊥ := by
  classical
  have local_hollow (p : Finset I) :
      rest (rest (family s t x y p)) ≤ LinearMap.range (hollowLinear (F := F)) :=
    (Submodule.comap_mono (Submodule.comap_mono (family_le_fullFamily s t x y p))).trans hh
  have hP : rest (rest (family s t x y g.P)) = ⊥ := by
    exact local_right (fun i : ↥g.P => s i) (fun i => t i) (fun i => x i) (fun i => y i)
      _ rfl (fun i => (g.p_spec i i.2).2) (fun i => (g.p_spec i i.2).1) hp (local_hollow g.P)
  have hQ : rest (rest (family s t x y g.Q)) = ⊥ := by
    have hproj := proj_family_zero s t x y g.Q (fun i hi => Or.inl (g.q_spec i hi).1)
    exact local_left (fun i : ↥g.Q => s i) (fun i => t i) (fun i => x i) (fun i => y i)
      _ rfl (fun i => (g.q_spec i i.2).2) hq (by rw [hproj]; simp) (local_hollow g.Q)
  have hR := zero_wing (fun i : ↥g.R => s i) (fun i => t i) (fun i => x i) (fun i => y i)
    (family s t x y g.R) rfl (fun i => (g.r_spec i i.2).1) (fun i => (g.r_spec i i.2).2)
  have hJ (p : ↥g.J) : rest (rest (family s t x y p)) = ⊥ := by
    exact local_left (fun i : ↥(p : Finset I) => s i) (fun i => t i) (fun i => x i) (fun i => y i)
      _ rfl (fun i => ((g.mixed p p.2).2 i i.2).2) (hw p) (hz p).le (local_hollow p)
  rw [hrest, split_four]
  · simp [hP,hQ,hR.2 (local_hollow g.R),hJ]
  · rw [← hrest, hd, hR.1, finrank_bot, add_zero]

end W4Review
