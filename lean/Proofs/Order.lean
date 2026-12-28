module
import all Std.Sat.CNF.Sat
public import Proofs.Sort100
public import Mathlib.Order.MinMax
public import Mathlib.Tactic.Linarith

public section
namespace Archive.Sort100
open Std.Sat

variable {α : Type} [LinearOrder α]
def Trace (ns : List Node) (v : Nat → α) : Prop :=
  ∀ n ∈ ns, v n.lo = min (v n.x) (v n.y) ∧ v (n.lo+1) = max (v n.x) (v n.y)

-- Acyclicity ensures the trace condition is never vacuous.
theorem extend (ns : List Node) (i : Nat) (hw : well i ns = true) (x : Nat → α) :
    ∃ v, (∀ k, k < i → v k = x k) ∧ Trace ns v := by
  induction ns generalizing i x with
  | nil => exact ⟨x, by simp, by simp [Trace]⟩
  | cons n ns ih =>
    simp only [well,Bool.and_eq_true,decide_eq_true_eq,beq_iff_eq] at hw
    obtain ⟨⟨⟨⟨hx,hy⟩,hl⟩,_⟩,hr⟩ := hw
    let y := fun k => if k = i then min (x n.x) (x n.y)
      else if k = i+1 then max (x n.x) (x n.y) else x k
    obtain ⟨v,hv,ht⟩ := ih (i+2) hr y
    have keep (k) (hk : k < i) : v k = x k := by
      rw [hv k (by omega)]
      simp [y, show k ≠ i by omega, show k ≠ i+1 by omega]
    refine ⟨v,keep,?_⟩
    intro m hm
    rcases List.mem_cons.mp hm with rfl | hm
    · rw [hl, hv i (by omega), hv (i+1) (by omega),keep _ hx,keep _ hy]
      simp [y]
    · exact ht _ hm

theorem bounded (ns : List Node) (i : Nat) (h : well i ns = true) :
    ∀ n ∈ ns, n.x < 2150 ∧ n.y < 2150 ∧ n.lo < 2150 ∧ n.lo+1 < 2150 := by
  induction ns generalizing i with
  | nil => simp
  | cons n ns ih =>
    simp only [well,Bool.and_eq_true,decide_eq_true_eq,beq_iff_eq] at h
    intro m hm
    rcases List.mem_cons.mp hm with rfl | hm
    · omega
    · exact ih _ h.2 _ hm

def holds (a : Nat → Bool) (c : Cl) := (CNF.Clause.ofLiterals c).eval a

lemma gateTrue (a : Nat → Bool) (n : Node)
    (l : a n.lo = (a n.x && a n.y)) (h : a (n.lo+1) = (a n.x || a n.y)) :
    ∀ c ∈ encode n, holds a c = true := by
  simp only [encode,List.forall_mem_cons,holds,CNF.Clause.eval,CNF.Clause.literals_ofLiterals,List.any_cons,List.any_nil,l,h]
  cases hx : a n.x <;> cases hy : a n.y <;> simp_all

lemma testTrue (a : Nat → Bool) (o : Nat → Nat) (i : Nat)
    (h : a (2150+i) = (a (o i) && !a (o (i+1)))) :
    ∀ c ∈ test o i, holds a c = true := by
  simp only [test,List.forall_mem_cons,holds,CNF.Clause.eval,CNF.Clause.literals_ofLiterals,List.any_cons,List.any_nil,h]
  cases hx : a (o i) <;> cases hy : a (o (i+1)) <;> simp_all

lemma satisfy (cs : List Cl) (a : Nat → Bool) (h : ∀ c ∈ cs, holds a c = true) :
    CNF.eval a ⟨(cs.map CNF.Clause.ofLiterals).toArray⟩ = true := by
  simp only [CNF.eval, Array.all_eq_true]
  intro j hj
  have mem := Array.getElem_mem hj
  simp only [List.mem_toArray,List.mem_map] at mem
  obtain ⟨c,hc,hc'⟩ := mem
  rw [← hc']
  exact h c hc

lemma combine (ns : List Node) (o : Nat → Nat) (a : Nat → Bool)
    (hn : ∀ n ∈ ns, ∀ c ∈ encode n, holds a c = true)
    (hq : ∀ j ∈ pairs, ∀ c ∈ test o j, holds a c = true)
    (hb : holds a (pairs.map fun j => (2150+j,true)) = true) :
    (inversion ns o).eval a = true := by
  apply satisfy
  intro c hc
  rcases List.mem_append.mp hc with h|h
  · rcases List.mem_append.mp h with h|h
    · obtain ⟨n,h1,h2⟩ := List.mem_flatMap.mp h
      exact hn n h1 _ h2
    · obtain ⟨k,h1,h2⟩ := List.mem_flatMap.mp h
      exact hq k h1 _ h2
  · rw [List.mem_singleton.mp h]
    exact hb

lemma flag (a : Nat → Bool) (i : Nat) (hi : i < 99) (h : a (2150+i) = true) :
    holds a (pairs.map fun j => (2150+j,true)) = true := by
  simp only [holds,CNF.Clause.eval,CNF.Clause.literals_ofLiterals,List.any_eq_true]
  refine ⟨(2150+i,true), List.mem_map.mpr ⟨i,List.mem_range.mpr hi,rfl⟩,?_⟩
  simp [h]

set_option maxHeartbeats 250000 in
theorem ordered (ns : List Node) (o : Nat → Nat) (v : Nat → α)
    (hw : well 100 ns = true) (ho : ∀ i < 100, o i < 2150)
    (hu : (inversion ns o).Unsat) (ht : Trace ns v) :
    ∀ i < 99, v (o i) ≤ v (o (i+1)) := by
  intro i hi
  by_contra bad
  let cut := fun k => decide (v (o (i+1)) < v k)
  let a := fun k => if k < 2150 then cut k
    else cut (o (k-2150)) && !cut (o (k-2150+1))
  have hn (n) (hm : n ∈ ns) : ∀ c ∈ encode n, holds a c = true := by
    obtain ⟨hx,hy,hl,hh⟩ := bounded _ _ hw n hm
    obtain ⟨h1,h2⟩ := ht n hm
    apply gateTrue
    · simp [a,hl,hx,hy,cut,h1,lt_min_iff]
    · simp [a,hh,hx,hy,cut,h2,lt_max_iff]
  have hq (j) (hj : j ∈ pairs) : ∀ c ∈ test o j, holds a c = true := by
    have := List.mem_range.mp hj
    apply testTrue
    simp [a,ho j (by omega),ho (j+1) (by omega)]
  have hb := flag a i hi (by simp [a,cut,lt_of_not_ge bad])
  have sat := combine ns o a hn hq hb
  exact Bool.false_ne_true ((hu a).symm.trans sat)

lemma permutes (ns : List Node) (v : Nat → α) (ht : Trace ns v) :
    ((produced ns).map v).Perm ((consumed ns).map v) := by
  induction ns with
  | nil => exact List.Perm.refl []
  | cons n ns ih =>
    have pair : [v n.lo, v (n.lo+1)].Perm [v n.x, v n.y] := by
      obtain ⟨hx,hy⟩ := ht n List.mem_cons_self
      rw [hx,hy]
      rcases le_total (v n.x) (v n.y) with h|h
      · rw [min_eq_left h,max_eq_right h]
      · rw [min_eq_right h,max_eq_left h]
        exact List.Perm.swap _ _ _
    exact pair.append (ih (fun m hm => ht m (List.mem_cons_of_mem n hm)))

lemma conserve (v x : Nat → α) (ht : Trace nodes v) (hv : ∀ k, k < 100 → v k = x k) :
    (inputs.map x).Perm (finalIds.map v) := by
  have p := wiring.map v
  rw [List.map_append,List.map_append] at p
  have e : inputs.map v = inputs.map x := List.map_congr_left fun k hk =>
    hv k (List.mem_range.mp hk)
  rw [e] at p
  apply (List.perm_append_right_iff ((consumed nodes).map v)).mp
  exact (List.Perm.append_left _ (permutes nodes v ht).symm).trans p

theorem sorting (x : Nat → α) :
    ∃ v, (∀ k, k < 100 → v k = x k) ∧ Trace nodes v ∧
      (inputs.map x).Perm (finalIds.map v) ∧ ∀ i < 99, v (outputs i) ≤ v (outputs (i+1)) := by
  obtain ⟨v,hv,ht⟩ := extend _ _ valid.1 x
  have ho := valid.2
  simp only [List.all_eq_true,List.mem_range,decide_eq_true_eq] at ho
  exact ⟨v,hv,ht,conserve v x ht hv,ordered nodes outputs v valid.1 ho noInversion ht⟩

end Archive.Sort100
