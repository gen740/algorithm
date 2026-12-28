module
public import Proofs.Rank
public import Proofs.Shared
public import Mathlib.Data.Fintype.Powerset
public section
namespace Archive.Shared
open Finset

abbrev Index (h : ℕ) := Σ s : Finset (Fin h), Fin (h+1-s.card)

theorem size (h : ℕ) : 2*Fintype.card (Index h) = (h+2)*2^h := by
  unfold Index
  rw [Fintype.card_sigma]
  simpa only [powerset_univ,card_univ,Fintype.card_fin] using
    count (univ : Finset (Fin h))

-- Only entries with J ⊆ I are needed. Here I △ J = I \ J and I ∩ J = J.
theorem minimal {K T : Type} [Field K] [Fintype T] (h : ℕ)
    (a b : T → Finset (Fin h) → K) (c : Index h → T → K)
    (H : ∀ i j, j ⊆ i → ∀ k : Index h,
      ∑ t, c k t * (a t i*b t j) = if k.1 = i \ j ∧ k.2.val = j.card then 1 else 0) :
    (h+2)*2^h ≤ 2*Fintype.card T := by
  classical
  have witness (l : Index h) : ∃ j : Finset (Fin h), j ⊆ l.1ᶜ ∧ j.card = l.2.val := by
    apply exists_subset_card_eq
    rw [card_compl,Fintype.card_fin]
    have := l.2.isLt
    omega
  choose y hy hz using witness
  rw [← size]
  apply Nat.mul_le_mul_left
  apply Archive.lower a b c (fun k => k.1 ∪ y k) y
  intro k l
  have diff : (l.1 ∪ y l) \ y l = l.1 := by
    ext x
    have hx : x ∈ y l → x ∉ l.1 := fun t => mem_compl.mp (hy l t)
    simp only [mem_sdiff,mem_union]
    tauto
  rw [H _ _ subset_union_right, diff,hz]
  have eq : (k.fst = l.fst ∧ k.snd.val = l.snd.val) ↔ k = l := by
    constructor
    · obtain ⟨s,u⟩ := k
      obtain ⟨t,v⟩ := l
      change (s = t ∧ u.val = v.val) → _
      rintro ⟨rfl,e⟩
      rw [Fin.ext e]
    · rintro rfl
      exact ⟨rfl,rfl⟩
  simp only [eq]

end Archive.Shared
