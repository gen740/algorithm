module
public import Proofs.Forest
public import Proofs.Slice
@[expose] public section
namespace Archive.ForestTable
open Finset Archive.Substitution Archive.Forest Archive.Slice

def pad (t : Table) (i j k : ℕ) : ℚ :=
  if i < t.n ∧ j < t.m ∧ k < t.k then cell t i j k else 0

def view (t : Table) (flip : Bool) (i j k : ℕ) : ℚ :=
  if flip then pad t k j i else pad t i j k

lemma extend (t : Table) (flip : Bool) {r : ℕ} (plan : Has t r) :
    ∃ a b c : Forms (Fin r) ℚ, coeff univ a b c = view t flip := by
  obtain ⟨a,b,c,h⟩ := plan
  let cut (n : ℕ) (d : Forms (Fin r) ℚ) : Forms (Fin r) ℚ := fun p i => if i < n then d p i else 0
  have eq (i j k) : coeff univ (cut t.n a) (cut t.m b) (cut t.k c) i j k = pad t i j k := by
    by_cases x : i < t.n
    · by_cases y : j < t.m
      · by_cases z : k < t.k
        · simpa [coeff,cut,pad,x,y,z] using h i j k x y z
        · simp [coeff,cut,pad,z]
      · simp [coeff,cut,pad,y]
    · simp [coeff,cut,pad,x]
  cases flip
  · exact ⟨_,_,_,funext fun i => funext fun j => funext fun k => eq i j k⟩
  · refine ⟨cut t.k c, cut t.m b, cut t.n a,?_⟩
    funext i j k
    change _ = pad t k j i
    rw [← eq]
    exact sum_congr rfl fun _ _ => by ring

-- Finitely checked hypotheses plus zero padding, including a possible port reversal.
theorem certify (t : Table) (flip : Bool) (V E U R : Finset ℕ)
    (n : ℕ) (size : t.n = n ∧ t.m = n ∧ t.k = n)
    (tree : Peel (view t flip) V E)
    (left : ∀ i ∈ U, ∀ j ∈ U, view t flip i 0 j ≠ 0 ↔ i = j)
    (lz : ∀ i ∈ U, ∀ j ∈ range n, ∀ k ∈ range n, (j ∈ V ∪ R ∨ k = 0) → view t flip i j k = 0)
    (right : ∀ i ∈ R, ∀ j ∈ R, view t flip 0 i j ≠ 0 ↔ i = j)
    (rz : ∀ i ∈ R, ∀ j ∈ range n, ∀ k ∈ range n, (j ∈ V ∨ k ∈ insert 0 V) → view t flip j i k = 0)
    (value : view t flip 0 0 0 ≠ 0)
    (lin : ∀ i ∈ V, ∀ j ∈ V, view t flip 0 j i ≠ 0 ↔ i = j)
    (vzero : ∀ i ∈ insert 0 V, ∀ j ∈ V, view t flip i j 0 = 0)
    (lzero : ∀ i ∈ V, ∀ j ∈ V, ∀ k ∈ V, view t flip i j k = 0)
    {r : ℕ} (p : Has t r) : 1 + V.card + 2*E.card + U.card + R.card ≤ r := by
  obtain ⟨a,b,c,eq⟩ := extend t flip p
  have h := Archive.Forest.lower (s:=univ) (a:=a) (b:=b) (c:=c) V E U R
  rw [eq] at h
  have l (i) (u : i ∈ U) (j k) (hk : j ∈ V ∪ R ∨ k = 0) : view t flip i j k = 0 := by
    by_cases x : j < n
    · by_cases y : k < n
      · exact lz i u j (mem_range.mpr x) k (mem_range.mpr y) hk
      · simp [view,pad,size.1,size.2.1,size.2.2,y]
    · simp [view,pad,size.2.1,x]
  have g (i) (u : i ∈ R) (j k) (hk : j ∈ V ∨ k ∈ insert 0 V) : view t flip j i k = 0 := by
    by_cases x : j < n
    · by_cases y : k < n
      · exact rz i u j (mem_range.mpr x) k (mem_range.mpr y) hk
      · simp [view,pad,size.1,size.2.2,y]
    · simp [view,pad,size.1,size.2.2,x]
  simpa using h tree left l right g value lin vzero lzero

end Archive.ForestTable
