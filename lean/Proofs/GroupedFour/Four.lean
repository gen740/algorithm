import Proofs.GroupedFour.Split
namespace W4Review
open Module Submodule
variable {F A B J : Type} [Field F] [AddCommGroup A] [Module F A]
  [AddCommGroup B] [Module F B] [FiniteDimensional F A] [FiniteDimensional F B]
  [Fintype J]

theorem split_four (P Q R : Submodule F (A × B)) (G : J → Submodule F (A × B))
    (hd : finrank F (proj (P ⊔ Q ⊔ R ⊔ ⨆ j, G j)) =
      finrank F (proj P) + finrank F (proj Q) + finrank F (proj R) +
        ∑ j, finrank F (proj (G j))) :
    rest (P ⊔ Q ⊔ R ⊔ ⨆ j, G j) = rest P ⊔ rest Q ⊔ rest R ⊔ ⨆ j, rest (G j) := by
  let T : Option (Option (Option J)) → Submodule F (A × B) :=
    fun i => i.elim P (fun k => k.elim Q (fun l => l.elim R G))
  have h : (⨆ i, T i) = P ⊔ Q ⊔ R ⊔ ⨆ j, G j := by
    simp [T, iSup_option, sup_assoc]
  rw [← h, rest_iSup]
  · simp [T, iSup_option, sup_assoc]
  · rw [h, hd]
    simp [T, Fintype.sum_option, add_assoc]
    rfl
end W4Review
