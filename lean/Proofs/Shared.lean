module
public import Mathlib.LinearAlgebra.Matrix.Rank
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Linarith

public section
namespace Archive.Shared
open Finset

theorem count {α : Type} [DecidableEq α] (s : Finset α) :
    2 * (∑ t ∈ s.powerset, (s.card+1-t.card)) = (s.card+2)*2^s.card := by
  induction s using Finset.induction_on with
  | empty => simp
  | @insert a s ha ih =>
    rw [sum_powerset_insert ha,card_insert_of_notMem ha]
    have one : ∑ t ∈ s.powerset, (s.card+1+1-t.card) =
        ∑ t ∈ s.powerset, ((s.card+1-t.card)+1) := by
      apply sum_congr rfl
      intro t ht
      have := card_le_card (mem_powerset.mp ht)
      omega
    have two : ∑ t ∈ s.powerset, (s.card+1+1-(insert a t).card) =
        ∑ t ∈ s.powerset, (s.card+1-t.card) := by
      apply sum_congr rfl
      intro t ht
      rw [card_insert_of_notMem (show a ∉ t from fun h => ha (mem_powerset.mp ht h))]
      omega
    rw [one,two, sum_add_distrib, sum_const,smul_eq_mul,card_powerset,pow_succ]
    linarith

theorem walsh {α K : Type} [DecidableEq α] [CommRing K] (s u : Finset α) :
    ∑ t ∈ (s ∩ u).powerset, (-2:K)^t.card = (-1:K)^(s ∩ u).card := by
  have h := prod_one_add (f := fun _ : α => (-2:K)) (s ∩ u)
  rw [show (1:K)+ -2 = -1 by ring] at h
  simpa using h.symm

-- Every interpolation denominator has both factors in the claimed interval.
theorem denominators (h t u : ℕ) (h1 : u < t) (h2 : t ≤ h) :
    t^2-u^2 = (t-u)*(t+u) ∧ 1 ≤ t-u ∧ t-u ≤ 2*h-1 ∧
    1 ≤ t+u ∧ t+u ≤ 2*h-1 := by
  refine ⟨?_, by omega, by omega, by omega, by omega⟩
  rw [Nat.sub_mul]
  simp only [Nat.mul_add, pow_two, Nat.mul_comm u t]
  omega

theorem insufficient (q h : ℕ) (hq : 1 ≤ q) :
    (q-1)/2 < h ↔ q ≤ 2*h := by omega

end Archive.Shared
