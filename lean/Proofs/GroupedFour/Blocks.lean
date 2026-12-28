import Proofs.GroupedFour.Capacity
import Mathlib.LinearAlgebra.Matrix.Rank

namespace W4Review
open Module Submodule
noncomputable section

abbrev E (F : Type) := Edge → F
abbrev V (F : Type) := Vertex → F
abbrev Z (F : Type) := Matrix Edge Edge F
abbrev M (F : Type) := Matrix Vertex Edge F
abbrev Pair (F : Type) := M F × M F
abbrev H (F : Type) := Matrix Vertex Vertex F
abbrev Block (F : Type) := Z F × Pair F × H F

variable {F : Type} [Field F]

def block (s t : E F) (x y : V F) : Block F :=
  (Matrix.vecMulVec s t, (Matrix.vecMulVec x t, Matrix.vecMulVec y s), Matrix.vecMulVec x y)

section
variable {A B : Type} [AddCommGroup A] [Module F A] [AddCommGroup B] [Module F B]

def proj (U : Submodule F (A × B)) := U.map (LinearMap.fst F A B)
def rest (U : Submodule F (A × B)) := U.comap (LinearMap.inr F A B)

theorem mem_proj {U : Submodule F (A × B)} {x : A} :
    x ∈ proj U ↔ ∃ y, (x,y) ∈ U := by
  constructor
  · rintro ⟨⟨x,y⟩,h,rfl⟩
    exact ⟨y,h⟩
  · rintro ⟨y,h⟩
    exact ⟨(_,y),h,rfl⟩

theorem mem_rest {U : Submodule F (A × B)} {y : B} :
    y ∈ rest U ↔ (0,y) ∈ U := Iff.rfl

theorem dim_map_inj {f : A →ₗ[F] B} (hf : Function.Injective f) (U : Submodule F A) :
    finrank F (U.map f) = finrank F U := by
  rw [← LinearMap.range_domRestrict]
  exact LinearMap.finrank_range_of_inj (hf.comp U.subtype_injective)

theorem dim_split [FiniteDimensional F A] [FiniteDimensional F B] (U : Submodule F (A × B)) :
    finrank F (proj U) + finrank F (rest U) = finrank F U := by
  have h := ((LinearMap.fst F A B).domRestrict U).finrank_range_add_finrank_ker
  rw [LinearMap.range_domRestrict, ← finrank_map_subtype_eq U,
    LinearMap.ker_domRestrict, map_comap_eq, U.range_subtype, LinearMap.ker_fst, inf_comm] at h
  unfold proj rest
  rw [← dim_map_inj (f := LinearMap.inr F A B) LinearMap.inr_injective (comap (LinearMap.inr F A B) U), map_comap_eq]
  exact h
end

def diagCross : V F →ₗ[F] Pair F := crossLinear.prod crossLinear

structure Required (U : Submodule F (Block F)) : Prop where
  left : ∀ S : Submodule F (E F), (∀ z ∈ proj U, ∀ j, (fun i => z i j) ∈ S) → S = ⊤
  right : ∀ S : Submodule F (E F), (∀ z ∈ proj U, ∀ i, (fun j => z i j) ∈ S) → S = ⊤
  mixed : LinearMap.range (diagCross (F := F)) ≤ proj (rest U)
  bottom : LinearMap.range (hollowLinear (F := F)) ≤ rest (rest U)

end
end W4Review
