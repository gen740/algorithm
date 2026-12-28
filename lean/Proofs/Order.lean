module
import all Std.Sat.CNF.Sat
public import Std
public meta import Std.Tactic.BVDecide.LRAT.Checker
public meta import Std.Tactic.BVDecide.LRAT.Parser
public import Mathlib.Order.MinMax
public import Mathlib.Tactic.Linarith

@[expose] public section
namespace Archive.Network
open Std.Sat

def schedule (levels : Array Nat) (g : Nat × Nat) : Array Nat :=
  let z := 1 + max levels[g.1]! levels[g.2]!
  (levels.set! g.1 z).set! g.2 z

open Std.Sat Std.Tactic.BVDecide

structure Node where
  x : Nat
  y : Nat
  lo : Nat

structure State where
  next : Nat
  wires : Array Nat
  nodes : Array Node

def gate (s : State) (g : Nat × Nat) : State :=
  let x := s.wires[g.1]!
  let y := s.wires[g.2]!
  ⟨s.next+2, (s.wires.set! g.1 s.next).set! g.2 (s.next+1),
    s.nodes.push ⟨x,y,s.next⟩⟩

def pairs (width : Nat) := List.range (width-1)

abbrev Cl := List (Nat × Bool)

def encode (n : Node) : List Cl :=
  let a := n.lo
  let b := a+1
  let x := n.x
  let y := n.y
  [[(x,false),(y,false),(a,true)], [(x,true),(a,false)], [(y,true),(a,false)],
   [(x,true),(y,true),(b,false)], [(x,false),(b,true)], [(y,false),(b,true)]]

def test (limit : Nat) (o : Nat → Nat) (i : Nat) : List Cl :=
  let x := o i
  let y := o (i+1)
  let b := limit+i
  [[(b,false),(x,true)], [(b,false),(y,false)], [(b,true),(x,false),(y,true)]]

def inversion (width limit : Nat) (ns : List Node) (o : Nat → Nat) : CNF Nat :=
  let bad := (pairs width).map fun i => (limit+i,true)
  let cs := ns.flatMap encode ++ (pairs width).flatMap (test limit o) ++ [bad]
  ⟨(cs.map CNF.Clause.ofLiterals).toArray⟩

def consumed (ns : List Node) := ns.flatMap fun n => [n.x,n.y]
def produced (ns : List Node) := ns.flatMap fun n => [n.lo,n.lo+1]
def well (limit : Nat) : Nat → List Node → Bool
  | _, [] => true
  | i, n::ns => n.x < i && n.y < i && n.lo == i && n.lo+1 < limit && well limit (i+2) ns

variable {width limit : Nat}
variable {α : Type} [LinearOrder α]
def Trace (ns : List Node) (v : Nat → α) : Prop :=
  ∀ n ∈ ns, v n.lo = min (v n.x) (v n.y) ∧ v (n.lo+1) = max (v n.x) (v n.y)

-- Acyclicity ensures the trace condition is never vacuous.
theorem extend (ns : List Node) (i : Nat) (hw : well limit i ns = true) (x : Nat → α) :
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

theorem bounded (ns : List Node) (i : Nat) (h : well limit i ns = true) :
    ∀ n ∈ ns, n.x < limit ∧ n.y < limit ∧ n.lo < limit ∧ n.lo+1 < limit := by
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
    (h : a (limit+i) = (a (o i) && !a (o (i+1)))) :
    ∀ c ∈ test limit o i, holds a c = true := by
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
    (hq : ∀ j ∈ (pairs width), ∀ c ∈ test limit o j, holds a c = true)
    (hb : holds a ((pairs width).map fun j => (limit+j,true)) = true) :
    (inversion width limit ns o).eval a = true := by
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

lemma flag (a : Nat → Bool) (i : Nat) (hi : i < width-1) (h : a (limit+i) = true) :
    holds a ((pairs width).map fun j => (limit+j,true)) = true := by
  simp only [holds,CNF.Clause.eval,CNF.Clause.literals_ofLiterals,List.any_eq_true]
  refine ⟨(limit+i,true), List.mem_map.mpr ⟨i,List.mem_range.mpr hi,rfl⟩,?_⟩
  simp [h]

set_option maxHeartbeats 250000 in
theorem ordered (ns : List Node) (o : Nat → Nat) (v : Nat → α)
    (hw : well limit width ns = true) (ho : ∀ i < width, o i < limit)
    (hu : (inversion width limit ns o).Unsat) (ht : Trace ns v) :
    ∀ i < width-1, v (o i) ≤ v (o (i+1)) := by
  intro i hi
  by_contra bad
  let cut := fun k => decide (v (o (i+1)) < v k)
  let a := fun k => if k < limit then cut k
    else cut (o (k-limit)) && !cut (o (k-limit+1))
  have hn (n) (hm : n ∈ ns) : ∀ c ∈ encode n, holds a c = true := by
    obtain ⟨hx,hy,hl,hh⟩ := bounded _ _ hw n hm
    obtain ⟨h1,h2⟩ := ht n hm
    apply gateTrue
    · simp [a,hl,hx,hy,cut,h1,lt_min_iff]
    · simp [a,hh,hx,hy,cut,h2,lt_max_iff]
  have hq (j) (hj : j ∈ (pairs width)) : ∀ c ∈ test limit o j, holds a c = true := by
    have hj' : j < width-1 := List.mem_range.mp hj
    apply testTrue
    simp [a,ho j (by omega),ho (j+1) (by omega)]
  have hb := flag (width := width) (limit := limit) a i hi (by simp [a,cut,lt_of_not_ge bad])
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

-- Conservation holds for every valid trace, independently of the SAT certificate.
theorem conserveTrace (ns : List Node) (o : Nat → Nat) (v x : Nat → α)
    (wire : (List.range width ++ produced ns).Perm ((List.range width).map o ++ consumed ns))
    (ht : Trace ns v) (hv : ∀ k, k < width → v k = x k) :
    ((List.range width).map x).Perm (((List.range width).map o).map v) := by
  have p := wire.map v
  rw [List.map_append,List.map_append] at p
  have e : (List.range width).map v = (List.range width).map x := List.map_congr_left fun k hk =>
    hv k (List.mem_range.mp hk)
  rw [e] at p
  apply (List.perm_append_right_iff ((consumed ns).map v)).mp
  exact (List.Perm.append_left _ (permutes ns v ht).symm).trans p

-- Sizes and identifiers vary across certificates. The order proof is shared.
theorem certified (ns : List Node) (o : Nat → Nat) (x : Nat → α)
    (hw : well limit width ns = true) (ho : ∀ i < width, o i < limit)
    (wire : (List.range width ++ produced ns).Perm ((List.range width).map o ++ consumed ns))
    (unsat : (inversion width limit ns o).Unsat) :
    ∃ v, (∀ k, k < width → v k = x k) ∧ Trace ns v ∧
      ((List.range width).map x).Perm (((List.range width).map o).map v) ∧
      ∀ i < width-1, v (o i) ≤ v (o (i+1)) := by
  obtain ⟨v,hv,ht⟩ := extend _ _ hw x
  exact ⟨v,hv,ht,conserveTrace ns o v x wire ht hv,ordered ns o v hw ho unsat ht⟩

end Archive.Network
