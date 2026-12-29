-- SPDX-License-Identifier: Apache-2.0
import Bounds
namespace Eleven
structure Claim where
  shape : Shape
  w : Nat
  h : Nat
  c : Nat


def Sound (m : Claim) : Prop :=
  ∀ {α Q : Type} [Nonempty α] {test : Q → α → Bool} {s : List α} {v : Rel α},
    Chart test s m.shape v → Distinct test s →
    s.length ≤ m.w ∧
    (s.length = m.w → ∀ t, valid test t s → worst test t s ≤ m.h → m.c ≤ total test t s)

theorem start : Sound ⟨⟨0,0⟩,1,0,0⟩ := by
  intro α Q na test s v H D
  exact ⟨(empty H D).1,fun _ _ _ _ => Nat.zero_le _⟩

def base (w : Nat) : Nat := w * ((w-1).log2 + 1 + 1) - 2^((w-1).log2 + 1)

def score (m : Claim) (h : Nat) := max (base m.w) (if h ≤ m.h then m.c else 0)

variable {α Q : Type} [Nonempty α] {test : Q → α → Bool} {s : List α} {v : Rel α}

theorem score_ok {m : Claim} (good : Sound m)
    (H : Chart test s m.shape v) (D : Distinct test s) (size : s.length = m.w)
    {t : Alg α Q} (ok : valid test t s) {h : Nat} (fit : worst test t s ≤ h) :
    score m h ≤ total test t s := by
  have b := external ok ((m.w-1).log2+1)
  rw [size] at b
  unfold score base
  split
  · have := (good H D).2 size t ok (by omega)
    omega
  · omega

structure Part where
  m : Claim
  e : Link

structure Edge where
  l : Part
  r : Part

def consistent (m : Claim) (i j : Nat) (e : Edge) : Bool :=
  e.l.m.w + e.r.m.w == m.w &&
    links m.shape e.l.m.shape i j e.l.e && links m.shape e.r.m.shape j i e.r.e

def sufficient (m : Claim) (i j : Nat) (e : Edge) : Bool :=
  consistent m i j e && (decide (e.l.m.w > 2^(m.h-1)) || decide (e.r.m.w > 2^(m.h-1)) ||
    decide (m.c ≤ m.w + score e.l.m (m.h-1) + score e.r.m (m.h-1)))

variable {m : Claim} {i j : Nat} {e : Edge}

theorem edgeCap (H : Chart test s m.shape v) (D : Distinct test s)
    (hi : i < m.shape.n) (hj : j < m.shape.n) (ne : i ≠ j)
    (el : Sound e.l.m) (er : Sound e.r.m) (good : consistent m i j e) :
    s.length ≤ m.w := by
  obtain ⟨q,hq⟩ := H.query i j hi hj ne
  simp only [consistent,Bool.and_eq_true,beq_iff_eq] at good
  obtain ⟨l,r⟩ := children H hi hj ne good.1.2 good.2 q hq
  have la := (el l (List.Pairwise.filter _ D)).1
  have ra := (er r (List.Pairwise.filter _ D)).1
  have := partition test q s
  omega

theorem edgeCost (H : Chart test s m.shape v) (D : Distinct test s)
    (hi : i < m.shape.n) (hj : j < m.shape.n) (ne : i ≠ j)
    (el : Sound e.l.m) (er : Sound e.r.m) (good : sufficient m i j e)
    (size : s.length = m.w)
    (q : Q) (hq : test q = v i j)
    (a b : Alg α Q) (oa : valid test a (ys test q s)) (ob : valid test b (ns test q s))
    (fa : worst test a (ys test q s) ≤ m.h-1) (fb : worst test b (ns test q s) ≤ m.h-1) :
    m.c ≤ s.length + total test a (ys test q s) + total test b (ns test q s) := by
  simp only [sufficient,consistent,Bool.and_eq_true,beq_iff_eq,Bool.or_eq_true,
    decide_eq_true_eq] at good
  obtain ⟨l,r⟩ := children H hi hj ne good.1.1.2 good.1.2 q hq
  have dl : Distinct test (ys test q s) := List.Pairwise.filter _ D
  have dr : Distinct test (ns test q s) := List.Pairwise.filter _ D
  have la := (el l dl).1
  have ra := (er r dr).1
  have := partition test q s
  have ca := capacity oa fa
  have cb := capacity ob fb
  have sa := score_ok el l dl (by omega) oa fa
  have sb := score_ok er r dr (by omega) ob fb
  omega

def Unknown (p : Shape) (i j : Nat) := ¬p.has i j = true ∧ ¬p.has j i = true

def Covers (m : Claim) : Prop := ∀ i j, i < j → j < m.shape.n → Unknown m.shape i j →
  ∃ e : Edge, Sound e.l.m ∧ Sound e.r.m ∧ sufficient m i j e = true

theorem branch (H : Chart test s m.shape v) (D : Distinct test s)
    (size : s.length = m.w) (all : Covers m)
    (hi : i < m.shape.n) (hj : j < m.shape.n) (ne : i ≠ j)
    (un : Unknown m.shape i j) (q : Q) (hq : test q = v i j)
    (a b : Alg α Q) (oa : valid test a (ys test q s)) (ob : valid test b (ns test q s))
    (fa : worst test a (ys test q s) ≤ m.h-1) (fb : worst test b (ns test q s) ≤ m.h-1) :
    m.c ≤ s.length + total test a (ys test q s) + total test b (ns test q s) := by
  by_cases lt : i < j
  · obtain ⟨edge,el,er,ok⟩ := all i j lt hj un
    exact edgeCost H D hi hj ne el er ok size q hq a b oa ob fa fb
  obtain ⟨edge,el,er,ok⟩ := all j i (by omega) hi ⟨un.2,un.1⟩
  obtain ⟨u,hu⟩ := H.query j i hj hi ne.symm
  have eq : test u = fun x => !(test q x) :=
    funext fun x => by rw [hu,hq,H.rev i j hi hj ne x]
  have yl : ys test u s = ns test q s := by simp [ys,ns,eq]
  have yr : ns test u s = ys test q s := by simp [ys,ns,eq]
  have z := edgeCost H D hj hi ne.symm el er ok size u hu b a
    (by rwa [yl]) (by rwa [yr]) (by rwa [yl]) (by rwa [yr])
  rw [yl,yr] at z
  omega

theorem general (cap : ∀ {α Q : Type} [Nonempty α] {test : Q → α → Bool} {s : List α} {v : Rel α},
      Chart test s m.shape v → Distinct test s → s.length ≤ m.w)
    (cond : m.c = 0 ∨ (1 < m.w ∧ Covers m)) : Sound m := by
  intro α Q na test s v H D
  refine ⟨cap H D,?_⟩
  intro size t ok fit
  rcases cond with low|⟨big,all⟩
  · omega
  have nz : s ≠ [] := fun h => by simp [h] at size; omega
  induction t with
  | output x => rcases ok with h|h <;> simp [h] at size <;> omega
  | ask q a b il ir =>
    rw [total]
    simp only [worst,ite_eq_right nz] at fit
    obtain ⟨oa,ob⟩ := ok
    by_cases c : Constant s (test q)
    · obtain ⟨val,eq⟩ := c
      cases val with
      | true =>
        have es : ys test q s = s := List.filter_eq_self.mpr eq
        rw [es] at oa fit ⊢
        have := il oa (by omega)
        omega
      | false =>
        have es : ns test q s = s := List.filter_eq_self.mpr (fun x hx => by simp [eq x hx])
        rw [es] at ob fit ⊢
        have := ir ob (by omega)
        omega
    obtain ⟨i,j,hi,hj,ne,eq⟩ := (H.cover q).resolve_left c
    have un : Unknown m.shape i j := by
      rw [eq] at c
      exact ⟨fun f => c ⟨true,H.facts i j hi hj f⟩, fun f => c ⟨false,fun x hx => by
        rw [H.rev j i hj hi ne.symm x, H.facts j i hj hi f x hx]; rfl⟩⟩
    exact branch H D size all hi hj ne un q eq a b oa ob (by omega) (by omega)
end Eleven
