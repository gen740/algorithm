-- SPDX-License-Identifier: Apache-2.0
import Eleven
namespace Eleven
variable {α Q : Type} {test : Q → α → Bool} {s : List α} {t : Alg α Q}

theorem powBound (h : Nat) : h+1 ≤ 2^h := by
  induction h with
  | zero => decide
  | succ h ih => rw [Nat.pow_succ]; omega

/-- This bound holds for *every* supporting slope d+1, without a height restriction. -/
theorem external (ok : valid test t s) (d : Nat) :
    s.length * (d+1) ≤ total test t s + 2^d := by
  induction t generalizing s d with
  | output x =>
    rcases ok with rfl|rfl <;> simp [total,powBound]
  | ask q l r il ir =>
    rw [total]
    cases d with
    | zero => simp; omega
    | succ d =>
      obtain ⟨ol,orr⟩ := ok
      have bl := il ol d
      have br := ir orr d
      rw [← partition test q s,Nat.pow_succ]
      simp only [Nat.add_mul,Nat.mul_add,Nat.mul_one] at bl br ⊢
      omega

theorem capacity (ok : valid test t s) {h : Nat} (fit : worst test t s ≤ h) :
    s.length ≤ 2^h := by
  induction t generalizing s h with
  | output x =>
    have := powBound h
    rcases ok with rfl|rfl <;> simp <;> omega
  | ask q l r il ir =>
    by_cases e : s = []
    · simp [e]
    simp only [worst, ite_eq_right e] at fit
    cases h with
    | zero => omega
    | succ h =>
      obtain ⟨ol,orr⟩ := ok
      have bl := il ol (h:=h) (by omega)
      have br := ir orr (h:=h) (by omega)
      rw [← partition test q s,Nat.pow_succ]
      omega
end Eleven
