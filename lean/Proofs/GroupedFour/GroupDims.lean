import Proofs.GroupedFour.Allocation
import Proofs.GroupedFour.Classify
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Data.Fintype.Sum

open Finset Module
open scoped BigOperators

namespace W4Review

variable {F E ι : Type*} [DivisionRing F] [AddCommGroup E] [Module F E]
  [FiniteDimensional F E] [Fintype ι] [DecidableEq ι]

private noncomputable def dim (U : Submodule F E) : ℕ := finrank F U

/-- The subgroup dimensions follow by allocating increments with each group
    as the initial subspace in turn. -/
theorem group_dimensions (W : ι → Submodule F E) (P Q : Submodule F E)
    (a c b : ι → ℕ) (k e : ℕ)
    (hk : 6 ≤ k) (hke : k + e ≤ 10)
    (hpos : ∀ i, 0 < a i ∧ 0 < c i ∧ 0 < b i)
    (hshape : ∀ i, a i + c i ≤ b i + 1)
    (hsum : ∑ i, b i = k) (hA : 6 ≤ ∑ i, a i) (hB : 6 ≤ ∑ i, c i)
    (hK : finrank F (P ⊔ Q ⊔ ⨆ i, W i : Submodule F E) = 4 + e)
    (hp : finrank F P ≤ e) (hq : finrank F Q ≤ e)
    (hL : ∀ J : Finset ι, finrank F (Q ⊔ J.sup W : Submodule F E) ≤
      e + W4Hand.capacity (∑ i ∈ J, a i))
    (hR : ∀ J : Finset ι, finrank F (P ⊔ J.sup W : Submodule F E) ≤
      e + W4Hand.capacity (∑ i ∈ J, c i))
    (hNo4 : ¬ (4 ≤ finrank F P ∧ 4 ≤ finrank F Q)) :
    (∀ i, b i = 1 ∧ a i = 1 ∧ c i = 1) ∧ k + e = 10 ∧
      finrank F P ≤ 1 ∧ finrank F Q ≤ 1 ∧ (∀ i, finrank F (W i) ≤ 1) ∧
      finrank F (P ⊔ Q ⊔ ⨆ i, W i : Submodule F E) =
        finrank F P + finrank F Q + ∑ i, finrank F (W i) := by
  let V : Fin 2 ⊕ ι → Submodule F E := Sum.elim (fun w => if w = 0 then P else Q) W
  let l : Fin 2 ⊕ ι := Sum.inl 0
  let r : Fin 2 ⊕ ι := Sum.inl 1
  have hVl : V l = P := rfl
  have hVr : V r = Q := rfl
  have hJoin : (⨆ s, V s) = P ⊔ Q ⊔ ⨆ i, W i := by
    rw [iSup_sum]
    have hWings : (⨆ w : Fin 2, V (Sum.inl w)) = P ⊔ Q := by
      apply le_antisymm
      · apply iSup_le
        intro w
        change (if w = 0 then P else Q) ≤ P ⊔ Q
        split
        · exact le_sup_left
        · exact le_sup_right
      · apply sup_le
        · exact le_iSup (fun w : Fin 2 => V (Sum.inl w)) 0
        · exact le_iSup (fun w : Fin 2 => V (Sum.inl w)) 1
    rw [hWings]
    rfl
  have hTotal (M : Fin 2 ⊕ ι → ℕ)
      (h : (∑ j, M j) = finrank F (⨆ j, V j : Submodule F E)) :
      M l + M r + (∑ i, M (Sum.inr i)) =
        finrank F (P ⊔ Q ⊔ ⨆ i, W i : Submodule F E) := by
    rw [Fintype.sum_sum_type, Fin.sum_univ_two] at h
    exact h.trans (congrArg dim hJoin)
  have hWing (M : Fin 2 ⊕ ι → ℕ)
      (hSub : ∀ J : Finset (Fin 2 ⊕ ι), (∑ j ∈ J, M j) ≤
        finrank F (J.sup V : Submodule F E)) (w : Fin 2) :
      M (Sum.inl w) ≤ finrank F (V (Sum.inl w)) := by
    have hs := hSub {Sum.inl w}
    change (∑ j ∈ ({Sum.inl w} : Finset (Fin 2 ⊕ ι)), M j) ≤
      dim (({Sum.inl w} : Finset (Fin 2 ⊕ ι)).sup V) at hs
    rwa [sum_singleton, sup_singleton] at hs
  have hSubset (M : Fin 2 ⊕ ι → ℕ)
      (hSub : ∀ J : Finset (Fin 2 ⊕ ι), (∑ j ∈ J, M j) ≤
        finrank F (J.sup V : Submodule F E)) (w : Fin 2) (J : Finset ι) :
      (∑ i ∈ J, M (Sum.inr i)) + M (Sum.inl w) ≤
        finrank F (V (Sum.inl w) ⊔ J.sup W : Submodule F E) := by
    let CJ := J.map (Function.Embedding.inr : ι ↪ Fin 2 ⊕ ι)
    have hw : Sum.inl w ∉ CJ := by simp [CJ]
    have hs := hSub (insert (Sum.inl w) CJ)
    change (∑ j ∈ insert (Sum.inl w) CJ, M j) ≤ dim ((insert (Sum.inl w) CJ).sup V) at hs
    rw [sum_insert hw, sup_insert] at hs
    change M (Sum.inl w) + (∑ j ∈ J.map Function.Embedding.inr, M j) ≤
      dim (V (Sum.inl w) ⊔ (J.map Function.Embedding.inr).sup V) at hs
    rw [sum_map, sup_map, Nat.add_comm] at hs
    exact hs
  let wing := if k = 6 then 1 else 0
  have certificate (first : Fin 2 ⊕ ι) :
      ∃ M : Fin 2 ⊕ ι → ℕ,
        M first = dim (V first) ∧
        M l + M r + (∑ i, M (Sum.inr i)) = dim (P ⊔ Q ⊔ ⨆ i, W i) ∧
        (∀ i, b i = 1 ∧ a i = 1 ∧ c i = 1) ∧ k + e = 10 ∧
        M l = wing ∧ M r = wing ∧ ∀ i, M (Sum.inr i) = 1 := by
    obtain ⟨M, hFirst, hFull, hSub⟩ := allocate V first
    have hMl : M l ≤ dim P := (hWing M hSub 0).trans_eq (congrArg dim hVl)
    have hMr : M r ≤ dim Q := (hWing M hSub 1).trans_eq (congrArg dim hVr)
    have hAll := hTotal M hFull
    have hLc (J : Finset ι) :
        (∑ i ∈ J, M (Sum.inr i)) + M r ≤ e + W4Hand.capacity (∑ i ∈ J, a i) :=
      (hSubset M hSub 1 J).trans_eq
        (congrArg dim (congrArg (· ⊔ J.sup W) hVr)) |>.trans (hL J)
    have hRc (J : Finset ι) :
        (∑ i ∈ J, M (Sum.inr i)) + M l ≤ e + W4Hand.capacity (∑ i ∈ J, c i) :=
      (hSubset M hSub 0 J).trans_eq
        (congrArg dim (congrArg (· ⊔ J.sup W) hVl)) |>.trans (hR J)
    obtain ⟨hUnits, hCases⟩ := W4Hand.classify a c b (fun i => M (Sum.inr i))
      k e (M l) (M r) hk hke hpos hshape hsum hA hB
      (hMl.trans hp) (hMr.trans hq) (hAll.trans hK) hLc hRc
    refine ⟨M, hFirst, hAll, hUnits, ?_⟩
    rcases hCases with ⟨hk', he, hl, hr, hm⟩ | ⟨hk', he, hl, hr, hm⟩ | ⟨hk', he, hl, hr, hm⟩
    · exact (hNo4 ⟨hl ▸ hMl, hr ▸ hMr⟩).elim
    · exact ⟨by omega, by simpa [wing, hk'] using hl, by simpa [wing, hk'] using hr, hm⟩
    · exact ⟨by omega, by simpa [wing, hk'] using hl, by simpa [wing, hk'] using hr, hm⟩
  obtain ⟨M, hFirst, hAll, hUnits, hEq, hMl, hMr, hMix⟩ := certificate l
  have hdimP : dim P = wing := (hFirst.trans (congrArg dim hVl)).symm.trans hMl
  have hdimQ : dim Q = wing := by
    obtain ⟨N, hQr, _, _, _, _, hNr, _⟩ := certificate r
    exact (hQr.trans (congrArg dim hVr)).symm.trans hNr
  have hdimW (i : ι) : finrank F (W i) = 1 := by
    obtain ⟨N, hWi, _, _, _, _, _, hNi⟩ := certificate (Sum.inr i)
    exact hWi.symm.trans (hNi i)
  have hWingLe : wing ≤ 1 := by dsimp [wing]; split <;> omega
  refine ⟨hUnits, hEq, hdimP.le.trans hWingLe, hdimQ.le.trans hWingLe,
    fun i => (hdimW i).le, ?_⟩
  calc
    _ = M l + M r + (∑ i, M (Sum.inr i)) := hAll.symm
    _ = _ := by
      rw [hMl.trans hdimP.symm, hMr.trans hdimQ.symm]
      congr 1
      exact sum_congr rfl (fun i _ => (hMix i).trans (hdimW i).symm)

end W4Review
