-- SPDX-License-Identifier: Apache-2.0
import Eleven
namespace Eleven
structure Row (n : Nat) where
  val : Nat → Nat
  inj : ∀ i j, i < n → j < n → val i = val j → i = j
  onto : ∀ j, j < n → ∃ i, i < n ∧ val i = j

variable {n : Nat}
instance : Nonempty (Row n) := ⟨⟨id, fun _ _ _ _ e => e, fun j h => ⟨j,h,rfl⟩⟩⟩

def liftRank (k x : Nat) := if x < k then x else x+1
def insertRow (x : Row n) (k : Fin (n+1)) : Row (n+1) where
  val := fun i => match i with
    | 0 => k.val
    | j+1 => liftRank k.val (x.val j)
  inj := by
    intro i j hi hj e
    cases i <;> cases j <;> simp only [liftRank] at e
    · rfl
    · split at e <;> omega
    · split at e <;> omega
    · apply congrArg Nat.succ
      apply x.inj _ _ (by omega) (by omega)
      split at e <;> split at e <;> omega
  onto := by
    intro j hj
    by_cases e : j = k.val
    · exact ⟨0,by omega,e.symm⟩
    by_cases lt : j < k.val
    · obtain ⟨i,hi,ei⟩ := x.onto j (by omega)
      exact ⟨i+1,by omega,by simp [liftRank,ei,lt]⟩
    · obtain ⟨i,hi,ei⟩ := x.onto (j-1) (by omega)
      refine ⟨i+1,by omega,?_⟩
      simp only [liftRank,ei]; split <;> omega

def orders : (n : Nat) → List (Row n)
  | 0 => [⟨id, fun _ _ _ _ e => e, fun j h => ⟨j,h,rfl⟩⟩]
  | n+1 => (orders n).flatMap (fun x => (List.finRange (n+1)).map (insertRow x))

def fact : Nat → Nat
  | 0 => 1
  | n+1 => fact n * (n+1)

theorem count (n : Nat) : (orders n).length = fact n := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [orders,List.length_flatMap,List.length_map,
      List.length_finRange,List.map_const',List.sum_replicate_nat,ih,fact]

abbrev Pair (n : Nat) := Fin n × Fin n
def cmp (q : Pair n) (x : Row n) : Bool := decide (x.val q.1.val < x.val q.2.val)
def readRow (i j : Nat) (x : Row n) := decide (x.val i < x.val j)

theorem sameOld (x : Row n) (k : Fin (n+1)) (i j : Fin n) :
    cmp (i.succ,j.succ) (insertRow x k) = cmp (i,j) x := by
  simp only [cmp,Fin.val_succ,insertRow,liftRank]
  split <;> split <;> exact decide_eq_decide.mpr (by omega)

theorem sep (n : Nat) : Distinct cmp (orders n) := by
  induction n with
  | zero => simp [Distinct,orders]
  | succ n ih =>
    rw [Distinct,orders,List.pairwise_flatMap]
    constructor
    · intro x _
      rw [List.pairwise_map]
      apply List.Pairwise.imp _ (List.nodup_finRange (n+1))
      intro k l ne
      obtain ⟨j,hj,ej⟩ := x.onto (min k.val l.val) (by omega)
      refine ⟨(0, (⟨j,hj⟩ : Fin n).succ),?_⟩
      simp only [cmp,Fin.val_zero,Fin.val_succ,insertRow,liftRank,ej]
      split <;> split <;> simp only [ne_eq,decide_eq_decide] <;> omega
    · refine List.Pairwise.imp ?_ ih
      rintro x y ⟨⟨i,j⟩,h⟩ u hu v hv
      obtain ⟨k,_,rfl⟩ := List.mem_map.mp hu
      obtain ⟨l,_,rfl⟩ := List.mem_map.mp hv
      exact ⟨(i.succ,j.succ),by rw [sameOld,sameOld]; exact h⟩

theorem initial (s : List (Row n)) : Chart cmp s ⟨n,0⟩ readRow := by
  constructor
  · simp only [readRow,decide_eq_true_eq]
    intro i j k x a b; omega
  · intro i j hi hj ne x
    have neq : x.val i ≠ x.val j := fun e => ne (x.inj i j hi hj e)
    simp only [readRow, ← decide_not, decide_eq_decide]; omega
  · simp [Shape.has]
  · exact fun i j hi hj _ => ⟨(⟨i,hi⟩,⟨j,hj⟩),rfl⟩
  · rintro ⟨i,j⟩
    by_cases eq : i.val = j.val
    · exact Or.inl ⟨false,fun x _ => by simp [cmp,eq]⟩
    · exact Or.inr ⟨i,j,i.isLt,j.isLt,eq,rfl⟩

theorem count11 : (orders 11).length = 39916800 :=
  (count 11).trans (by decide +kernel)

-- If a full order were missing, adjoining it would violate the verified capacity.
theorem complete {w c h : Nat} (bound : Upper ⟨n,0⟩ w c h)
    (size : (orders n).length = w) (x : Row n) :
    ∃ y ∈ orders n, ∀ q : Pair n, cmp q x = cmp q y := by
  by_cases hx : ∃ y ∈ orders n, ∀ q : Pair n, cmp q x = cmp q y
  · exact hx
  exfalso
  have dis : Distinct cmp (x :: orders n) := by
    refine List.pairwise_cons.mpr ⟨?_,sep n⟩
    intro y hy
    exact Classical.byContradiction fun h => hx ⟨y,hy,fun q =>
      Classical.byContradiction fun ne => h ⟨q,ne⟩⟩
  have b := (bound (initial _) dis).1
  simp only [List.length_cons,size] at b
  omega

end Eleven
