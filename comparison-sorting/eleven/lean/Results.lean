-- SPDX-License-Identifier: Apache-2.0
import Witnesses
import Bounds
import Orders
namespace Eleven
abbrev Sorter := Alg (Row 11) (Pair 11)
abbrev sorts (t : Sorter) := valid cmp t (orders 11)
abbrev calls (t : Sorter) := total cmp t (orders 11)
abbrev height (t : Sorter) := worst cmp t (orders 11)

theorem allOrders (x : Row 11) : ∃ y ∈ orders 11, ∀ q : Pair 11, cmp q x = cmp q y :=
  complete mean961 count11 x

theorem fast : ∃ t : Sorter, sorts t ∧ calls t ≤ 1011271936 ∧ height t ≤ 27 :=
  (mean961 (initial _) (sep 11)).2

theorem short : ∃ t : Sorter, sorts t ∧ calls t ≤ 1011283712 ∧ height t ≤ 26 :=
  (cap925 (initial _) (sep 11)).2

theorem worstLower (t : Sorter) (ok : sorts t) : 26 ≤ height t := by
  by_cases h : height t ≤ 25
  · have hc := capacity ok h
    rw [count11, show (2:Nat)^25 = 33554432 by decide +kernel] at hc
    omega
  · omega

theorem bestWorst : (∃ t, sorts t ∧ height t = 26) ∧ (∀ t, sorts t → height t ≥ 26) := by
  obtain ⟨t,ok,_,h⟩ := short
  exact ⟨⟨t,ok,Nat.le_antisymm h (worstLower t ok)⟩,worstLower⟩

theorem treeLower (t : Sorter) (ok : sorts t) : 1010644736 ≤ calls t := by
  have b := external ok 26
  rw [count11, show (2:Nat)^26 = 67108864 by decide +kernel] at b
  unfold calls
  omega

def simultaneous (t : Sorter) : Prop := sorts t ∧
  (∀ u, sorts u → height t ≤ height u) ∧ (∀ u, sorts u → calls t ≤ calls u)

theorem separation (bound : ∀ t, sorts t → height t ≤ 26 → 1011271937 ≤ calls t) :
    ¬ ∃ t, simultaneous t := by
  rintro ⟨t,ok,ht,ct⟩
  obtain ⟨u,hu,_,su⟩ := short
  obtain ⟨v,hv,cv,_⟩ := fast
  have hb := bound t ok (Nat.le_trans (ht u hu) su)
  have hc := Nat.le_trans (ct v hv) cv
  omega
end Eleven
