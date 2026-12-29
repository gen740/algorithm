-- SPDX-License-Identifier: Apache-2.0
import Results
import Execution
namespace Eleven

/-- Only the ordering of the eleven keys matters. The value of a Row at
indices beyond the eleven keys need not agree with its representative. -/
def same (x y : Row 11) := ∀ q : Pair 11, cmp q x = cmp q y
def correctOrder (t : Sorter) := ∀ x, same x (execute cmp t x)

theorem follow (t : Sorter) {x y : Row 11} (e : same x y) :
    execute cmp t x = execute cmp t y ∧ pathLength cmp t x = pathLength cmp t y := by
  induction t with
  | output r => exact ⟨rfl,rfl⟩
  | ask q a b ia ib =>
    simp only [execute,pathLength,e q,ia.1,ia.2,ib.1,ib.2,and_self]

theorem validOrder {t : Sorter} (ok : sorts t) : correctOrder t := by
  intro x
  obtain ⟨y,hy,e⟩ := allOrders x
  rw [(follow t e).1,returns cmp ok y hy]
  exact e

noncomputable def label (x : Row 11) : Row 11 := Classical.choose (allOrders x)
theorem labelOk (x : Row 11) : label x ∈ orders 11 ∧ same x (label x) :=
  Classical.choose_spec (allOrders x)

noncomputable def relabel : Sorter → Sorter
  | .output r => .output (label r)
  | .ask q a b => .ask q (relabel a) (relabel b)

theorem relabelOk (t : Sorter) (x : Row 11) :
    execute cmp (relabel t) x = label (execute cmp t x) := by
  induction t with
  | output _ => rfl
  | ask q a b ia ib => simp only [relabel,execute,ia,ib]; split <;> rfl

theorem pickUnique {x y : Row 11} {s : List (Row 11)}
    (hs : Distinct cmp s) (hx : x ∈ s) (hy : y ∈ s) (e : same x y) : x = y := by
  induction s with
  | nil => simp at hx
  | cons a s ih =>
    obtain ⟨d,h⟩ := List.pairwise_cons.mp hs
    rcases List.mem_cons.mp hx with rfl|hx <;> rcases List.mem_cons.mp hy with eq|hy
    · exact eq.symm
    · obtain ⟨q,ne⟩ := d y hy
      exact False.elim (ne (e q))
    · subst y
      obtain ⟨q,ne⟩ := d x hx
      exact False.elim (ne (e q).symm)
    · exact ih h hx hy

theorem canonical {t : Sorter} (ok : correctOrder t) : sorts (relabel t) := by
  apply correct cmp (sep 11)
  intro x hx
  rw [relabelOk]
  obtain ⟨mem,eq⟩ := labelOk (execute cmp t x)
  exact pickUnique (sep 11) mem hx (fun q => ((ok x q).trans (eq q)).symm)

theorem costsPreserved (t : Sorter) :
    height (relabel t) = height t ∧ calls (relabel t) = calls t := by
  suffices ∀ s, worst cmp (relabel t) s = worst cmp t s ∧ total cmp (relabel t) s = total cmp t s from
    this (orders 11)
  induction t with
  | output => exact fun _ => ⟨rfl,rfl⟩
  | ask q a b ia ib =>
    intro s
    simp only [relabel,worst,total,(ia _).1,(ia _).2,(ib _).1,(ib _).2,and_self]

theorem actualMax (t : Sorter) (h : Nat) :
    height t ≤ h ↔ ∀ x, pathLength cmp t x ≤ h := by
  unfold height
  rw [maxPaths]
  constructor
  · intro bound x
    obtain ⟨y,m,e⟩ := allOrders x
    rw [(follow t e).2]
    exact bound y m
  · exact fun bound x _ => bound x

theorem actualSum (t : Sorter) :
    calls t = ((orders 11).map (pathLength cmp t)).sum := sumPaths cmp t _

def optimalOrder (t : Sorter) :=
  correctOrder t ∧ (∀ u, correctOrder u → height t ≤ height u) ∧
    (∀ u, correctOrder u → calls t ≤ calls u)

theorem extend (separated : ¬ ∃ t, simultaneous t) : ¬ ∃ t, optimalOrder t := by
  rintro ⟨t,ok,h,c⟩
  apply separated
  refine ⟨relabel t,canonical ok,?_,?_⟩
  · intro u hu
    rw [(costsPreserved t).1]
    exact h u (validOrder hu)
  · intro u hu
    rw [(costsPreserved t).2]
    exact c u (validOrder hu)
end Eleven
