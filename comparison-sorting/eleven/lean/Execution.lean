-- SPDX-License-Identifier: Apache-2.0
import Eleven
namespace Eleven
variable {α Q : Type} (test : Q → α → Bool)

/-- Execute the adaptive procedure on one input. -/
def execute : Alg α Q → α → α
  | .output r, _ => r
  | .ask q l r, x => if test q x then execute l x else execute r x

def pathLength : Alg α Q → α → Nat
  | .output _, _ => 0
  | .ask q l r, x => 1 + if test q x then pathLength l x else pathLength r x

theorem returns {t : Alg α Q} {s : List α} (ok : valid test t s) :
    ∀ x ∈ s, execute test t x = x := by
  induction t generalizing s with
  | output r => rcases ok with rfl | rfl <;> simp [execute]
  | ask q l r il ir =>
    obtain ⟨ol,orr⟩ := ok
    intro x hx
    rw [execute]
    split
    · exact il ol x (List.mem_filter.mpr ⟨hx,by assumption⟩)
    · rename_i h
      exact ir orr x (List.mem_filter.mpr ⟨hx,by simp [h]⟩)

/-- Distinct responses ensure the converse, including the singleton leaf case. -/
theorem correct {t : Alg α Q} {s : List α} (D : Distinct test s)
    (ok : ∀ x ∈ s, execute test t x = x) : valid test t s := by
  induction t generalizing s with
  | output r =>
    cases s with
    | nil => exact Or.inl rfl
    | cons x xs =>
      have eq : r = x := ok x (by simp)
      subst x
      cases xs with
      | nil => exact Or.inr rfl
      | cons y ys =>
        obtain ⟨q,h⟩ := (List.pairwise_cons.mp D).1 y (by simp)
        have yr : r = y := ok y (by simp)
        exact False.elim (h (congrArg (test q) yr))
  | ask q l r il ir =>
    constructor
    · apply il (List.Pairwise.filter _ D)
      intro x hx
      obtain ⟨mem,b⟩ := List.mem_filter.mp hx
      simpa [execute,b] using ok x mem
    · apply ir (List.Pairwise.filter _ D)
      intro x hx
      obtain ⟨mem,b⟩ := List.mem_filter.mp hx
      simp at b
      simpa [execute,b] using ok x mem

theorem sumPaths (t : Alg α Q) (s : List α) :
    total test t s = (s.map (pathLength test t)).sum := by
  induction t generalizing s with
  | output r =>
    induction s with
    | nil => rfl
    | cons a xs ih => simpa [pathLength, total] using ih
  | ask q l r il ir =>
    rw [total,il,ir]
    induction s with
    | nil => simp [ys,ns]
    | cons x xs ih =>
      unfold ys ns at *
      simp [pathLength] at ih
      cases eq : test q x <;> simp [pathLength,eq] <;> omega

theorem maxPaths (t : Alg α Q) (s : List α) (h : Nat) :
    worst test t s ≤ h ↔ ∀ x ∈ s, pathLength test t x ≤ h := by
  induction t generalizing s h with
  | output r => simp [worst,pathLength]
  | ask q l r il ir =>
    by_cases e : s = []
    · simp [e,worst]
    rw [worst,ite_eq_right e]
    constructor
    · intro fit x hx
      rw [pathLength]
      split
      · have := (il (ys test q s) (h-1)).mp (by omega) x
          (List.mem_filter.mpr ⟨hx,by assumption⟩)
        omega
      · rename_i f
        have := (ir (ns test q s) (h-1)).mp (by omega) x
          (List.mem_filter.mpr ⟨hx,by simp [f]⟩)
        omega
    · intro fit
      obtain ⟨x,hx⟩ := List.exists_mem_of_ne_nil s e
      have first := fit x hx
      rw [pathLength] at first
      have a : worst test l (ys test q s) ≤ h-1 := by
        apply (il _ _).mpr
        intro y hy
        obtain ⟨mem,b⟩ := List.mem_filter.mp hy
        have k := fit y mem
        simp [pathLength,b] at k
        omega
      have b : worst test r (ns test q s) ≤ h-1 := by
        apply (ir _ _).mpr
        intro y hy
        obtain ⟨mem,b⟩ := List.mem_filter.mp hy
        have k := fit y mem
        simp at b
        simp [pathLength,b] at k
        omega
      omega
end Eleven
