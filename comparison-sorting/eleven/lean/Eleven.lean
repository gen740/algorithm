-- SPDX-License-Identifier: Apache-2.0
import Std
namespace Eleven

variable {α Q : Type} {test : Q → α → Bool}
inductive Alg (α Q : Type) where
  | output (order : α)
  | ask (q : Q) (l r : Alg α Q)

variable (test) in
def ys (q : Q) (s : List α) := s.filter (test q)
variable (test) in
def ns (q : Q) (s : List α) := s.filter (fun x => !(test q x))

variable (test) in
def valid : Alg α Q → List α → Prop
  | .output x, s => s = [] ∨ s = [x]
  | .ask q l r, s => valid l (ys test q s) ∧ valid r (ns test q s)
variable (test) in
def total : Alg α Q → List α → Nat
  | .output _, _ => 0
  | .ask q l r, s => s.length + total l (ys test q s) + total r (ns test q s)
variable (test) in
def worst : Alg α Q → List α → Nat
  | .output _, _ => 0
  | .ask q l r, s => if s = [] then 0 else
      1 + max (worst l (ys test q s)) (worst r (ns test q s))

variable (test) in
theorem partition (q : Q) (s : List α) :
    (ys test q s).length + (ns test q s).length = s.length := by
  unfold ys ns
  induction s with
  | nil => rfl
  | cons a s ih =>
    cases h : test q a <;> simp [h] <;> omega


/-- The entry at i,j means key i is strictly below key j. -/
structure Shape where
  n : Nat
  bits : Nat
  deriving Repr
abbrev Rel (α : Type) := Nat → Nat → α → Bool

-- Entries are packed column by column above the diagonal. A link
-- must justify each entry even if the hint generator is incorrect.
@[inline] def Shape.has (p : Shape) (i j : Nat) : Bool :=
  let y := j.toUInt64
  decide (i < j) && ((p.bits.toUInt64 >>> (((y * (y-1)) >>> 1) + i.toUInt64)) &&& 1) == 1

def Constant (s : List α) (v : α → Bool) := ∃ b, ∀ x ∈ s, v x = b

/-- A chart relates concrete questions to a usually smaller comparison problem.
Each question still needs to be represented, unless its outcome is determined.
Both orientations of every live comparison must be available. -/
structure Chart (test : Q → α → Bool) (s : List α) (p : Shape) (v : Rel α) : Prop where
  trans : ∀ i j k x, v i j x → v j k x → v i k x
  rev : ∀ i j, i < p.n → j < p.n → i ≠ j → ∀ x, v j i x = !(v i j x)
  facts : ∀ i j, i < p.n → j < p.n → p.has i j → ∀ x ∈ s, v i j x
  query : ∀ i j, i < p.n → j < p.n → i ≠ j → ∃ q, test q = v i j
  cover : ∀ q, Constant s (test q) ∨
    ∃ i j, i < p.n ∧ j < p.n ∧ i ≠ j ∧ test q = v i j

structure Link where
  flip : Bool
  perm : Nat
  inv : Nat
  deriving Repr

@[inline] def slot (code i : Nat) : Nat :=
  ((code.toUInt64 >>> (i.toUInt64 <<< 2)) &&& 15).toNat

def Link.pull (e : Link) (v : Rel α) : Rel α := fun i j =>
  if e.flip then v (slot e.perm j) (slot e.perm i)
  else v (slot e.perm i) (slot e.perm j)

@[inline] def forced (p : Shape) (a b i j : Nat) : Bool :=
  p.has i j || ((i == a || p.has i a) && (j == b || p.has b j))

@[inline] def kept (d : Shape) (e : Link) (i : Nat) : Bool :=
  slot e.inv i < d.n && slot e.perm (slot e.inv i) == i

/-- Two local obligations. Justify the facts used by the child, and
retain every vertex incident to a comparison that could still vary. -/
def links (p d : Shape) (a b : Nat) (e : Link) : Bool :=
  let small := List.range d.n
  let big := List.range p.n
  (small.all fun i =>
    slot e.perm i < p.n && slot e.inv (slot e.perm i) == i &&
    small.all fun j => !d.has i j ||
      if e.flip then forced p a b (slot e.perm j) (slot e.perm i)
      else forced p a b (slot e.perm i) (slot e.perm j)) &&
  (big.all fun i => kept d e i ||
    big.all fun j => i == j || forced p a b i j || forced p a b j i)

variable {s : List α} {p d : Shape} {v : Rel α} {a b : Nat}

theorem descend (H : Chart test s p v) (ha : a < p.n) (hb : b < p.n)
    {z : List α} (sub : ∀ x ∈ z, x ∈ s) (determined : ∀ x ∈ z, v a b x)
    {e : Link} (ok : links p d a b e) : Chart test z d (e.pull v) := by
  simp only [links, Bool.and_eq_true, List.all_eq_true, List.mem_range,
    decide_eq_true_eq, beq_iff_eq, Bool.or_eq_true] at ok
  have F (i j : Nat) (hi : i < p.n) (hj : j < p.n) (ij : forced p a b i j) :
      ∀ x ∈ z, v i j x := by
    intro x hx
    simp only [forced, Bool.and_eq_true, Bool.or_eq_true, beq_iff_eq] at ij
    have ab := determined x hx
    rcases ij with h | ⟨h,k⟩
    · exact H.facts i j hi hj h x (sub x hx)
    have ib : v i b x := by
      rcases h with rfl|h
      · exact ab
      · exact H.trans i a b x (H.facts i a hi ha h x (sub x hx)) ab
    rcases k with rfl|k
    · exact ib
    · exact H.trans i b j x ib (H.facts b j hb hj k x (sub x hx))
  have inj (i j : Nat) (hi : i < d.n) (hj : j < d.n) (hne : i ≠ j) :
      slot e.perm i ≠ slot e.perm j := by
    intro eq
    apply hne
    exact (ok.1 i hi).1.2.symm.trans ((congrArg (slot e.inv) eq).trans (ok.1 j hj).1.2)
  constructor
  · intro i j k x
    unfold Link.pull
    split
    · exact fun h k' => H.trans _ _ _ x k' h
    · exact H.trans _ _ _ x
  · intro i j hi hj hne x
    unfold Link.pull
    have h1 := (ok.1 i hi).1.1
    have h2 := (ok.1 j hj).1.1
    split
    · exact H.rev _ _ h2 h1 (inj i j hi hj hne).symm x
    · exact H.rev _ _ h1 h2 (inj i j hi hj hne) x
  · intro i j hi hj hij
    have f := (ok.1 i hi).2 j hj
    simp only [hij, Bool.not_true, Bool.false_eq_true, false_or] at f
    have h1 := (ok.1 i hi).1.1
    have h2 := (ok.1 j hj).1.1
    unfold Link.pull
    split
    · rename_i h; rw [ite_eq_left h] at f; exact F _ _ h2 h1 f
    · rename_i h; rw [ite_eq_right h] at f; exact F _ _ h1 h2 f
  · intro i j hi hj hne
    have h1 := (ok.1 i hi).1.1
    have h2 := (ok.1 j hj).1.1
    unfold Link.pull
    split
    · exact H.query _ _ h2 h1 (inj i j hi hj hne).symm
    · exact H.query _ _ h1 h2 (inj i j hi hj hne)
  · intro q
    rcases H.cover q with ⟨c,hc⟩|⟨i,j,hi,hj,ne,r⟩
    · exact Or.inl ⟨c, fun x hx => hc x (sub x hx)⟩
    rw [r]
    by_cases ij : forced p a b i j
    · exact Or.inl ⟨true,F i j hi hj ij⟩
    by_cases ji : forced p a b j i
    · exact Or.inl ⟨false,fun x hx => by rw [H.rev j i hj hi ne.symm x, F j i hj hi ji x hx]; rfl⟩
    right
    have ki := (ok.2 i hi).resolve_right (fun h => by
      rcases h j hj with (h|h)|h
      · exact ne h
      · exact ij h
      · exact ji h)
    have kj := (ok.2 j hj).resolve_right (fun h => by
      rcases h i hi with (h|h)|h
      · exact ne.symm h
      · exact ji h
      · exact ij h)
    simp only [kept, Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq] at ki kj
    have ni : slot e.inv i ≠ slot e.inv j :=
      fun e' => ne (ki.2.symm.trans ((congrArg (slot e.perm) e').trans kj.2))
    cases hf : e.flip with
    | false => exact ⟨_,_,ki.1,kj.1,ni, by simp [Link.pull,hf,ki.2,kj.2]⟩
    | true => exact ⟨_,_,kj.1,ki.1,ni.symm, by simp [Link.pull,hf,ki.2,kj.2]⟩

def Distinct (test : Q → α → Bool) (s : List α) :=
  s.Pairwise (fun x y => ∃ q, test q x ≠ test q y)

def Upper (p : Shape) (w c h : Nat) := ∀ {α Q : Type} [Nonempty α]
    {test : Q → α → Bool} {s : List α} {v : Rel α},
    Chart test s p v → Distinct test s →
    s.length ≤ w ∧ ∃ t, valid test t s ∧ total test t s ≤ c ∧ worst test t s ≤ h

theorem empty : Upper ⟨0,0⟩ 1 0 0 := by
  intro α Q na test s v H sep
  obtain ⟨x⟩ := na
  cases s with
  | nil => exact ⟨by simp, .output x, Or.inl rfl, by simp [total], by simp [worst]⟩
  | cons x xs =>
    cases xs with
    | nil => exact ⟨by simp, .output x, Or.inr rfl, by simp [total], by simp [worst]⟩
    | cons y ys =>
      obtain ⟨q,d⟩ := (List.pairwise_cons.mp sep).1 y (by simp)
      rcases H.cover q with ⟨c,h⟩|⟨i,j,hi,_⟩
      · exact False.elim (d ((h x (by simp)).trans (h y (by simp)).symm))
      · exact False.elim (Nat.not_lt_zero i hi)

theorem children {pL pR : Shape} {eL eR : Link}
    (H : Chart test s p v) (ha : a < p.n) (hb : b < p.n) (ab : a ≠ b)
    (hl : links p pL a b eL) (hr : links p pR b a eR) (q : Q) (hq : test q = v a b) :
    Chart test (ys test q s) pL (eL.pull v) ∧
    Chart test (ns test q s) pR (eR.pull v) := by
  constructor
  · apply descend H ha hb (fun x hx => (List.mem_filter.mp hx).1) _ hl
    exact fun x hx => hq ▸ (List.mem_filter.mp hx).2
  · apply descend H hb ha (fun x hx => (List.mem_filter.mp hx).1) _ hr
    intro x hx
    rw [H.rev a b ha hb ab x, ← hq]
    exact (List.mem_filter.mp hx).2

theorem combine {pL pR : Shape} {wl cl hl wr cr hr : Nat}
    (left : Upper pL wl cl hl) (right : Upper pR wr cr hr)
    (p : Shape) (a b : Nat) (eL eR : Link)
    (ok : (decide (a < p.n) && decide (b < p.n) && decide (a ≠ b) &&
      links p pL a b eL && links p pR b a eR) = true) :
    Upper p (wl+wr) (wl+wr+cl+cr) (1+max hl hr) := by
  intro α Q na test s v H sep
  simp only [Bool.and_eq_true, decide_eq_true_eq] at ok
  obtain ⟨⟨⟨⟨ha,hb⟩,ab⟩,el⟩,er⟩ := ok
  obtain ⟨q,hq⟩ := H.query a b ha hb ab
  obtain ⟨l,r⟩ := children H ha hb ab el er q hq
  obtain ⟨la,t,lt,lc,lh⟩ := left l (List.Pairwise.filter _ sep)
  obtain ⟨ra,u,rt,rc,rh⟩ := right r (List.Pairwise.filter _ sep)
  have := partition test q s
  refine ⟨by omega, .ask q t u, ⟨lt,rt⟩, ?_, ?_⟩
  · rw [total]; omega
  · rw [worst]; split <;> omega

end Eleven
