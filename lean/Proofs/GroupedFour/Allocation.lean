import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Fintype.Basic

open Finset Module
open scoped BigOperators

namespace W4Review

variable {F E ι : Type*} [DivisionRing F] [AddCommGroup E] [Module F E]
  [FiniteDimensional F E] [DecidableEq ι]

private noncomputable def dim (U : Submodule F E) : ℕ := finrank F U

/-- The marginal dimension gain is larger when adding to a smaller space. -/
private theorem increment_le {U W S : Submodule F E} (h : S ≤ W) :
    (finrank F (U ⊔ W : Submodule F E) - finrank F W) + finrank F S ≤
      finrank F (U ⊔ S : Submodule F E) := by
  have hFull := Submodule.finrank_sup_add_finrank_inf_eq U W
  have hPart := Submodule.finrank_sup_add_finrank_inf_eq U S
  have hInf := Submodule.finrank_mono (inf_le_inf_left U h)
  have hW := Submodule.finrank_mono (le_sup_right : W ≤ U ⊔ W)
  omega

private theorem allocate_on (V : ι → Submodule F E) (i₀ : ι) (T : Finset ι) :
    i₀ ∉ T → ∃ m : ι → ℕ, m i₀ = finrank F (V i₀) ∧
      (∑ i ∈ insert i₀ T, m i) = dim ((insert i₀ T).sup V) ∧
      ∀ J : Finset ι, J ⊆ insert i₀ T →
        (∑ i ∈ J, m i) ≤ dim (J.sup V) := by
  induction T using Finset.induction_on with
  | empty =>
    intro _
    let m := fun _ : ι => finrank F (V i₀)
    refine ⟨m, rfl, ?_, ?_⟩
    · change (∑ i ∈ ({i₀} : Finset ι), m i) = dim (({i₀} : Finset ι).sup V)
      rw [sup_singleton, sum_singleton]
      rfl
    intro J hJ
    have hSub : J ⊆ {i₀} := hJ
    rcases subset_singleton_iff.mp hSub with hEmpty | hSingleton
    · simp [hEmpty]
    · rw [hSingleton, sup_singleton]
      simp [m, dim]
  | insert j T hj ih =>
    intro h₀
    have hj₀ : j ≠ i₀ := fun h => h₀ (h ▸ mem_insert_self j T)
    have h₀T : i₀ ∉ T := fun h => h₀ (mem_insert_of_mem h)
    obtain ⟨m, hm₀, hTotal, hSubset⟩ := ih h₀T
    let S := insert i₀ T
    have hjS : j ∉ S := by
      intro hm
      rcases mem_insert.mp hm with he | he
      · exact hj₀ he
      · exact hj he
    let d := finrank F (V j ⊔ S.sup V : Submodule F E) - finrank F (S.sup V : Submodule F E)
    let m' := Function.update m j d
    have hSame (J : Finset ι) (hjJ : j ∉ J) :
        (∑ i ∈ J, m' i) = ∑ i ∈ J, m i := by
      apply sum_congr rfl
      intro i hi
      have hne : i ≠ j := fun he => hjJ (he ▸ hi)
      exact Function.update_of_ne hne _ _
    have hAdd (J : Finset ι) (hjJ : j ∉ J) :
        (∑ i ∈ insert j J, m' i) = d + ∑ i ∈ J, m i := by
      rw [sum_insert hjJ, hSame J hjJ]
      exact congrArg (· + ∑ i ∈ J, m i) (Function.update_self j d m)
    refine ⟨m', (Function.update_of_ne (Ne.symm hj₀) _ _).trans hm₀, ?_, ?_⟩
    · rw [insert_comm]
      change (∑ i ∈ insert j S, m' i) = dim ((insert j S).sup V)
      change (∑ i ∈ S, m i) = dim (S.sup V) at hTotal
      have hSup : (insert j S).sup V = V j ⊔ S.sup V := sup_insert
      rw [hAdd S hjS, hTotal, hSup]
      have hLe := Submodule.finrank_mono (le_sup_right : S.sup V ≤ V j ⊔ S.sup V)
      change d + finrank F (S.sup V : Submodule F E) =
        finrank F (V j ⊔ S.sup V : Submodule F E)
      dsimp [d]
      omega
    · rw [insert_comm]
      intro J hJ
      have hSub (i : ι) (hi : i ∈ J) (hne : i ≠ j) : i ∈ S :=
        (mem_insert.mp (hJ hi)).resolve_left hne
      by_cases hjJ : j ∈ J
      · have hRemove : J.erase j ⊆ S :=
          fun i hi => hSub i (mem_erase.mp hi).2 (mem_erase.mp hi).1
        have hPart := hSubset (J.erase j) hRemove
        have hIncr := increment_le (U := V j) (sup_mono (f := V) hRemove)
        have hReinsert := insert_erase hjJ
        have hSum : (∑ i ∈ J, m' i) = d + ∑ i ∈ J.erase j, m i := by
          conv_lhs => rw [← hReinsert]
          exact hAdd _ (notMem_erase _ _)
        rw [hSum]
        calc
          _ ≤ d + dim ((J.erase j).sup V) :=
            Nat.add_le_add_left hPart d
          _ ≤ dim (V j ⊔ (J.erase j).sup V) := hIncr
          _ = _ := by rw [← sup_insert, hReinsert]
      · rw [hSame J hjJ]
        exact hSubset J (fun i hi => hSub i hi (fun he => hjJ (he ▸ hi)))

/-- Inserting subspaces starting at a chosen index partitions the full dimension.
    Restricting the increments to any subset gives a lower bound on the dimension
    of that subset's sum. -/
theorem allocate [Fintype ι] (V : ι → Submodule F E) (i₀ : ι) :
    ∃ m : ι → ℕ, m i₀ = finrank F (V i₀) ∧
      (∑ i, m i) = finrank F (⨆ i, V i : Submodule F E) ∧
      ∀ J : Finset ι, (∑ i ∈ J, m i) ≤ finrank F (J.sup V : Submodule F E) := by
  obtain ⟨m, hm₀, hFull, hSub⟩ :=
    allocate_on V i₀ (univ.erase i₀) (notMem_erase _ _)
  rw [insert_erase (mem_univ i₀)] at hFull hSub
  exact ⟨m, hm₀, hFull.trans (congrArg dim (sup_univ_eq_iSup V)),
    fun J => hSub J (subset_univ _)⟩

end W4Review
