import Proofs.GroupedFour.CapacityNumber
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Finset.Card
import Mathlib.Data.Fintype.Basic

namespace W4Hand

open Finset
open scoped BigOperators

private theorem capacity_thresholds (r : ℕ) :
    (1 ≤ capacity r → 3 ≤ r) ∧ (2 ≤ capacity r → 5 ≤ r) ∧
      (3 ≤ capacity r → 6 ≤ r) := by
  unfold capacity
  split
  · omega
  split
  · omega
  split <;> omega

private theorem mul_card_le_sum {ι : Type*} (S : Finset ι) (f : ι → ℕ) (v : ℕ)
    (h : ∀ i ∈ S, v ≤ f i) : v * S.card ≤ ∑ i ∈ S, f i := by
  calc
    _ = ∑ _i ∈ S, v := by rw [sum_const, Nat.nsmul_eq_mul, Nat.mul_comm]
    _ ≤ _ := sum_le_sum h

private theorem eq_one_of_sum_eq_card {ι : Type*} [DecidableEq ι]
    {S : Finset ι} {f : ι → ℕ} (hpos : ∀ i ∈ S, 0 < f i)
    (hsum : (∑ i ∈ S, f i) = S.card) : ∀ i ∈ S, f i = 1 := by
  intro i hi
  have hr := mul_card_le_sum (S.erase i) f 1 (fun j hj =>
    hpos j (erase_subset _ _ hj))
  have hs := sum_erase_add S f hi
  have hc := card_erase_add_one hi
  have hp := hpos i hi
  omega

private theorem erase_one {ι : Type*} [DecidableEq ι] {S : Finset ι} {f : ι → ℕ}
    (hpos : ∀ i ∈ S, 0 < f i) (hsmall : (∑ i ∈ S, f i) < 2 * S.card) :
    ∃ i ∈ S, f i = 1 := by
  by_contra hn
  push Not at hn
  have hb := mul_card_le_sum S f 2 (fun i hi => by
    have hp := hpos i hi
    have hne := hn i hi
    omega)
  omega

/-- Put all positions of support one in a subset of size t. -/
private theorem sum_lower_from_subsets {ι : Type*} [DecidableEq ι]
    (S : Finset ι) (f : ι → ℕ) (t : ℕ)
    (ht : t ≤ S.card) (ht4 : t ≤ 4) (hpos : ∀ i ∈ S, 0 < f i)
    (hsmall : ∀ U ⊆ S, U.card = t → 5 ≤ ∑ i ∈ U, f i) :
    5 + 2 * (S.card - t) ≤ ∑ i ∈ S, f i := by
  let O := S.filter (fun i => f i = 1)
  have hO : O ⊆ S := filter_subset _ _
  have hOt : O.card ≤ t := by
    by_contra hn
    obtain ⟨U, hU, hUtc⟩ := exists_subset_card_eq (show t ≤ O.card by omega)
    have hs := hsmall U (hU.trans hO) hUtc
    have hsum : (∑ i ∈ U, f i) = U.card := calc
      _ = ∑ _i ∈ U, (1 : ℕ) := sum_congr rfl (fun i hi => (mem_filter.mp (hU hi)).2)
      _ = _ := by simp
    omega
  have hSc := card_sdiff_add_card_eq_card hO
  obtain ⟨R, hR, hRc⟩ := exists_subset_card_eq (s := S \ O)
    (show t - O.card ≤ (S \ O).card by omega)
  let U := O ∪ R
  have hdisj : Disjoint O R := disjoint_left.mpr (fun _ hi hj =>
    (mem_sdiff.mp (hR hj)).2 hi)
  have hU : U ⊆ S := union_subset hO (hR.trans sdiff_subset)
  have hUc : U.card = t := by
    change (O ∪ R).card = t
    rw [card_union_of_disjoint hdisj, hRc]
    omega
  have hmin := hsmall U hU hUc
  have hrest := mul_card_le_sum (S \ U) f 2 (fun i hi => by
    have hs := (mem_sdiff.mp hi).1
    have hp := hpos i hs
    have hn : f i ≠ 1 := fun he => (mem_sdiff.mp hi).2 (mem_union_left _ (mem_filter.mpr ⟨hs, he⟩))
    omega)
  rw [card_sdiff_of_subset hU, hUc] at hrest
  have hsum := sum_sdiff (f := f) hU
  omega

private theorem support_bound {ι : Type*} [DecidableEq ι]
    (S : Finset ι) (f m : ι → ℕ) (e q : ℕ)
    (hq : q ≤ e) (ht : e - q + 2 ≤ S.card) (ht4 : e - q + 2 ≤ 4)
    (hf : ∀ i ∈ S, 0 < f i) (hm : ∀ i ∈ S, 0 < m i)
    (hc : ∀ U : Finset ι, (∑ i ∈ U, m i) + q ≤ e + capacity (∑ i ∈ U, f i)) :
    5 + 2 * (S.card - (e - q + 2)) ≤ ∑ i ∈ S, f i := by
  apply sum_lower_from_subsets S f (e - q + 2) ht ht4 hf
  intro U hU hcard
  have hcount := mul_card_le_sum U m 1 (fun i hi => hm i (hU hi))
  have hcap := hc U
  exact (capacity_thresholds (∑ i ∈ U, f i)).2.1 (by omega)

def Outcomes {ι : Type*} (m : ι → ℕ) (k e p q : ℕ) : Prop :=
  (k = 6 ∧ e = 4 ∧ p = 4 ∧ q = 4 ∧ ∀ i, m i = 0) ∨
  (k = 6 ∧ e = 4 ∧ p = 1 ∧ q = 1 ∧ ∀ i, m i = 1) ∨
  (k = 7 ∧ e = 3 ∧ p = 0 ∧ q = 0 ∧ ∀ i, m i = 1)

private theorem classify_ordered {ι : Type*} [Fintype ι] [DecidableEq ι]
    (a c b m : ι → ℕ) (k e p q : ℕ)
    (hk : 6 ≤ k) (hke : k + e ≤ 10)
    (hpos : ∀ i, 0 < a i ∧ 0 < c i ∧ 0 < b i)
    (hshape : ∀ i, a i + c i ≤ b i + 1)
    (hsum : ∑ i, b i = k) (hA : 6 ≤ ∑ i, a i) (hB : 6 ≤ ∑ i, c i)
    (hp : p ≤ e) (hq : q ≤ e) (hpq : p ≤ q)
    (hcount : p + q + (∑ i, m i) = 4 + e)
    (hcL : ∀ J : Finset ι, (∑ i ∈ J, m i) + q ≤ e + capacity (∑ i ∈ J, a i))
    (hcR : ∀ J : Finset ι, (∑ i ∈ J, m i) + p ≤ e + capacity (∑ i ∈ J, c i)) :
    (∀ i, b i = 1 ∧ a i = 1 ∧ c i = 1) ∧ Outcomes m k e p q := by
  let S : Finset ι := univ.filter (fun i => 0 < m i)
  have hS : S ⊆ univ := subset_univ _
  have hm : ∀ i ∈ S, 0 < m i := fun _ hi => (mem_filter.mp hi).2
  have hposA : ∀ i ∈ S, 0 < a i := fun i _ => (hpos i).1
  have hposB : ∀ i ∈ S, 0 < c i := fun i _ => (hpos i).2.1
  have hposRank : ∀ i ∈ (univ : Finset ι), 0 < b i := fun i _ => (hpos i).2.2
  have hzero : ∀ i ∈ univ \ S, m i = 0 := by
    intro i hi
    have hn := (mem_sdiff.mp hi).2
    have hr : ¬ 0 < m i := fun hp => hn (mem_filter.mpr ⟨mem_univ i, hp⟩)
    omega
  have hactive : (∑ i ∈ S, m i) = ∑ i, m i := by
    have hs := sum_sdiff (f := m) hS
    rw [sum_eq_zero_iff.mpr hzero, zero_add] at hs
    exact hs
  have hcountS : p + q + (∑ i ∈ S, m i) = 4 + e := by
    rw [hactive]
    exact hcount
  have htotalCard : (univ : Finset ι).card ≤ k := by
    have ht := mul_card_le_sum univ b 1 hposRank
    rw [hsum] at ht
    omega
  have hScard := card_le_card hS
  have hgk : S.card ≤ k := hScard.trans htotalCard
  have hgm : S.card ≤ ∑ i ∈ S, m i := by
    simpa using mul_card_le_sum S m 1 hm
  have hdimA (i : ι) : a i ≤ b i := by
    have h := hshape i
    have hh := (hpos i).2.1
    omega
  have hdimB (i : ι) : c i ≤ b i := by
    have h := hshape i
    have hh := (hpos i).1
    omega
  have hinactiveA := sum_le_sum (s := univ \ S) (fun i _ => hdimA i)
  have hinactiveB := sum_le_sum (s := univ \ S) (fun i _ => hdimB i)
  have hsumA := sum_sdiff (f := a) hS
  have hsumB := sum_sdiff (f := c) hS
  have hsumRank := sum_sdiff (f := b) hS
  have hbudget := sum_le_sum (s := S) (fun i _ => hshape i)
  simp only [sum_add_distrib, sum_const, Nat.nsmul_eq_mul, Nat.mul_one] at hbudget
  have hAbound : (∑ i ∈ S, a i) ≤ S.card + 4 - e := by omega
  have hBbound : (∑ i ∈ S, c i) ≤ S.card + 4 - e := by omega
  have hbilateral : (∑ i ∈ S, a i) + (∑ i ∈ S, c i) ≤ k + S.card := by omega
  have hcap := hcL S
  have hcapAll : 4 ≤ p + capacity (∑ i ∈ S, a i) := by omega
  have he4 : e ≤ 4 := by omega
  have units (ht : k ≤ (univ : Finset ι).card) : ∀ i, b i = 1 ∧ a i = 1 ∧ c i = 1 := by
    have hEq : (∑ i, b i) = (univ : Finset ι).card := by omega
    intro i
    have hbi := eq_one_of_sum_eq_card hposRank hEq i (mem_univ i)
    have hpa := (hpos i).1
    have hpc := (hpos i).2.1
    exact ⟨hbi, by have := hdimA i; omega, by have := hdimB i; omega⟩
  have full (ht : k ≤ S.card) : S = univ :=
    eq_of_subset_of_card_le hS (htotalCard.trans ht)
  by_cases hp4 : p = 4
  · have hq4 : q = 4 := by omega
    have hkeq : k = 6 := by omega
    have heq : e = 4 := by omega
    have hsum0 : (∑ i, m i) = 0 := by omega
    have hm0 : ∀ i, m i = 0 := fun i =>
      sum_eq_zero_iff.mp hsum0 i (mem_univ i)
    have hfull : (∑ i, a i) + (∑ i, c i) ≤ k + (univ : Finset ι).card := by
      have h := sum_le_sum (s := univ) (fun i _ => hshape i)
      simpa only [sum_add_distrib, sum_const, Nat.nsmul_eq_mul, Nat.mul_one, hsum] using h
    exact ⟨units (by omega), Or.inl ⟨hkeq, heq, hp4, hq4, hm0⟩⟩
  have hp1 : p ≤ 1 := by
    by_contra hn
    have hh : p = 2 ∨ p = 3 := by omega
    rcases hh with h | h
    · have ha5 := (capacity_thresholds (∑ i ∈ S, a i)).2.1 (by omega)
      omega
    · have ha3 := (capacity_thresholds (∑ i ∈ S, a i)).1 (by omega)
      omega
  have ha6 := (capacity_thresholds (∑ i ∈ S, a i)).2.2 (by omega)
  have hgE : e + 2 ≤ S.card := by omega
  have hqbound : (e = 4 ∧ q ≤ 1) ∨ (e ≤ 3 ∧ q = 0) := by
    by_contra hn
    have hq1 : 0 < q := by omega
    have ht4 : e - q + 2 ≤ 4 := by omega
    have hl := support_bound S a m e q hq (by omega) ht4 hposA hm hcL
    omega
  rcases hqbound with ⟨heq, hq1⟩ | ⟨he3, hq0⟩
  · have hkeq : k = 6 := by omega
    have hg6 : S.card = 6 := by omega
    have hall := units (by omega)
    have hSfull := full (by omega)
    obtain ⟨i, hi, hm1⟩ := erase_one hm (by omega)
    have hsumI := sum_erase_add S m hi
    have hcI := card_erase_add_one hi
    have ha5 : (∑ j ∈ S.erase i, a j) = 5 := by
      calc
        _ = ∑ _ ∈ S.erase i, (1 : ℕ) := sum_congr rfl (fun j _ => (hall j).2.1)
        _ = 5 := by simpa using (show (S.erase i).card = 5 by omega)
    have hc := hcL (S.erase i)
    rw [ha5] at hc
    have hfive : capacity 5 = 2 := by decide
    have hpq1 : p = 1 ∧ q = 1 := by omega
    have hcounts : ∀ j, m j = 1 := by
      intro j
      have hj : j ∈ S := by rw [hSfull]; exact mem_univ _
      exact eq_one_of_sum_eq_card hm (by omega) j hj
    exact ⟨hall, Or.inr (Or.inl ⟨hkeq, heq, hpq1.1, hpq1.2, hcounts⟩)⟩
  have hp0 : p = 0 := by omega
  have hgE3 : e + 3 ≤ S.card := by
    by_contra hn
    have hgE2 : S.card = e + 2 := by omega
    by_cases he0 : e = 0
    · have htwo : ∃ i ∈ S, 2 ≤ m i := by
        by_contra hno
        push Not at hno
        have hs := sum_le_sum (s := S) (g := fun _ => 1) (fun i hi =>
          show m i ≤ 1 by have := hno i hi; omega)
        simp only [sum_const, Nat.nsmul_eq_mul, Nat.mul_one] at hs
        omega
      obtain ⟨i, hi, hmi⟩ := htwo
      have hc := hcL {i}
      rw [sum_singleton, sum_singleton] at hc
      have hs5 := (capacity_thresholds (a i)).2.1 (by omega)
      have hs3 : ∀ j ∈ S.erase i, 3 ≤ a j := by
        intro j hj
        have hmj := hm j (erase_subset _ _ hj)
        have hcj := hcL {j}
        rw [sum_singleton, sum_singleton] at hcj
        exact (capacity_thresholds (a j)).1 (by omega)
      have hrest := mul_card_le_sum (S.erase i) a 3 hs3
      have hSc := card_erase_add_one hi
      have hsplit := sum_erase_add S a hi
      omega
    · obtain ⟨i, hi, hmi⟩ := erase_one hm (by omega)
      have hsm := sum_erase_add S m hi
      have hsa := sum_erase_add S a hi
      have hpa := hposA i hi
      have hc := hcL (S.erase i)
      have h6 := (capacity_thresholds (∑ j ∈ S.erase i, a j)).2.2 (by omega)
      omega
  have heq : e = 3 := by
    by_contra hn
    have hL := support_bound S a m e q hq (by omega) (by omega) hposA hm hcL
    have hR := support_bound S c m e p hp (by omega) (by omega) hposB hm hcR
    omega
  have hg7 : S.card = 7 := by
    by_contra hn
    have hg6 : S.card = 6 := by omega
    obtain ⟨i, hi, hmi⟩ := erase_one hm (by omega)
    have hsm := sum_erase_add S m hi
    have hcA := hcL (S.erase i)
    have hcB := hcR (S.erase i)
    have hsa := sum_erase_add S a hi
    have hsb := sum_erase_add S c hi
    have hpa := hposA i hi
    have hpb := hposB i hi
    have ha6 := (capacity_thresholds (∑ j ∈ S.erase i, a j)).2.2 (by omega)
    have hb6 := (capacity_thresholds (∑ j ∈ S.erase i, c j)).2.2 (by omega)
    omega
  have hkeq : k = 7 := by omega
  have hSfull := full (by omega)
  have hcounts : ∀ j, m j = 1 := by
    intro j
    have hj : j ∈ S := by rw [hSfull]; exact mem_univ _
    exact eq_one_of_sum_eq_card hm (by omega) j hj
  exact ⟨units (by omega), Or.inr (Or.inr ⟨hkeq, heq, hp0, hq0, hcounts⟩)⟩

/-- The three feasible allocations, derived by considering the active components. -/
theorem classify {ι : Type*} [Fintype ι] [DecidableEq ι]
    (a c b m : ι → ℕ) (k e p q : ℕ)
    (hk : 6 ≤ k) (hke : k + e ≤ 10)
    (hpos : ∀ i, 0 < a i ∧ 0 < c i ∧ 0 < b i)
    (hshape : ∀ i, a i + c i ≤ b i + 1)
    (hsum : ∑ i, b i = k) (hA : 6 ≤ ∑ i, a i) (hB : 6 ≤ ∑ i, c i)
    (hp : p ≤ e) (hq : q ≤ e)
    (hcount : p + q + (∑ i, m i) = 4 + e)
    (hcL : ∀ J : Finset ι, (∑ i ∈ J, m i) + q ≤ e + capacity (∑ i ∈ J, a i))
    (hcR : ∀ J : Finset ι, (∑ i ∈ J, m i) + p ≤ e + capacity (∑ i ∈ J, c i)) :
    (∀ i, b i = 1 ∧ a i = 1 ∧ c i = 1) ∧ Outcomes m k e p q := by
  by_cases hpq : p ≤ q
  · exact classify_ordered a c b m k e p q hk hke hpos hshape hsum hA hB hp hq hpq hcount hcL hcR
  obtain ⟨hUnits, hCases⟩ := classify_ordered c a b m k e q p hk hke
    (fun i => ⟨(hpos i).2.1, (hpos i).1, (hpos i).2.2⟩)
    (fun i => by rw [Nat.add_comm]; exact hshape i)
    hsum hB hA hq hp (by omega) (by omega) hcR hcL
  refine ⟨fun i => ⟨(hUnits i).1, (hUnits i).2.2, (hUnits i).2.1⟩, ?_⟩
  rcases hCases with ⟨hk, he, hq, hp, hm⟩ | ⟨hk, he, hq, hp, hm⟩ | ⟨hk, he, hq, hp, hm⟩
  · exact Or.inl ⟨hk, he, hp, hq, hm⟩
  · exact Or.inr (Or.inl ⟨hk, he, hp, hq, hm⟩)
  · exact Or.inr (Or.inr ⟨hk, he, hp, hq, hm⟩)

end W4Hand
