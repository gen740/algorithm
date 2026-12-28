module
public import Mathlib.LinearAlgebra.Matrix.Rank
public import Mathlib.Tactic.Ring

@[expose] public section
namespace Archive.Hessian
open Finset
variable {d : ℕ} {K T : Type} [Field K]

-- D = all requested pairs, encoded as inl (i<j) or inr i for the diagonal.
-- Diagonal second derivatives use Taylor coordinates (divide by two).
abbrev Edge (d : ℕ) := {p : Fin d × Fin d // p.1 < p.2}
def splitPair (p : Fin d × Fin d) : Fin d ⊕ Edge d ⊕ Edge d :=
  if h : p.1 < p.2 then .inr (.inl ⟨p,h⟩)
  else if g : p.2 < p.1 then .inr (.inr ⟨p.swap,g⟩) else .inl p.1

def pairEquiv (d : ℕ) : Fin d × Fin d ≃ Fin d ⊕ Edge d ⊕ Edge d where
  toFun := splitPair
  invFun := Sum.elim (fun i => (i,i)) (Sum.elim Subtype.val (fun e => e.val.swap))
  left_inv := by
    rintro ⟨i,j⟩
    simp only [splitPair]
    split_ifs <;> simp_all
    omega
  right_inv := by
    rintro (i|⟨⟨i,j⟩,h⟩|⟨⟨i,j⟩,h⟩)
    · simp [splitPair]
    · simp [splitPair,h]
    · simp [splitPair,h,not_lt.mpr (le_of_lt h)]

theorem edgeCard (d : ℕ) : Fintype.card (Edge d) = d.choose 2 := by
  have h := Fintype.card_congr (pairEquiv d)
  simp only [Fintype.card_prod, Fintype.card_fin, Fintype.card_sum] at h
  rw [Nat.choose_two_right, Nat.mul_sub, Nat.mul_one]
  omega

def δ {X : Type} [DecidableEq X] (x y : X) : K := if x = y then 1 else 0


abbrev Pair (d : ℕ) := Edge d ⊕ Fin d
abbrev Slot {d : ℕ} (D : Finset (Pair d)) := Option (Fin d) ⊕ ↥D
variable {D : Finset (Pair d)} {L R : Finset ↥D}

abbrev low (i : Option (Fin d)) : Slot D := .inl i
abbrev z : Slot D := low none
abbrev v (i : Fin d) : Slot D := low (some i)
abbrev m (e : ↥D) : Slot D := .inr e

def ij : Pair d → Fin d × Fin d
  | .inl p => p.val
  | .inr i => (i,i)

def cross (u w x y : Slot D) : K := δ x u * δ y w + δ x w * δ y u

def inner (x y : Slot D) : Pair d → K
  | .inl p => cross (v p.val.1) (v p.val.2) x y
  | .inr i => δ x (v i) * δ y (v i)

def spec (L R : Finset ↥D) (x y : Slot D) : Slot D → K
  | .inl none => δ x z * δ y z
  | .inl (some i) => cross z (v i) x y
  | .inr e => inner x y e.val +
      (if e ∈ L then δ x (m e) * δ y z else 0) +
      (if e ∈ R then δ x z * δ y (m e) else 0)

abbrev Forms {d : ℕ} (D : Finset (Pair d)) (T K : Type) := T → Slot D → K

def coef (s : Finset T) (a b c : Forms D T K) (x y k : Slot D) : K :=
  ∑ t ∈ s, a t x * b t y * c t k

def Plan (K : Type) [Field K] (L R : Finset ↥D) (r : ℕ) : Prop :=
  ∃ (T : Type) (_ : Fintype T) (a b c : Forms D T K),
    Fintype.card T = r ∧ ∀ x y k, coef univ a b c x y k = spec L R x y k


variable {s : Finset T} {a b c : Forms D T K}

structure Core (s : Finset T) (a b c : Forms D T K) : Prop where
  left : ∀ i k, coef s a b c z (low i) (low k) = δ i k
  right : ∀ i k, coef s a b c (low i) z (low k) = δ i k
  gap : ∀ i, Sum.inr i ∉ D → ∀ k, coef s a b c (v i) (v i) k = 0
  sym : ∀ i j k, coef s a b c (v i) (v j) k = coef s a b c (v j) (v i) k
  hit : ∀ (e : ↥D) k, coef s a b c (v (ij e.val).1) (v (ij e.val).2) k = δ (m e) k

def Rows (L : Finset ↥D) (s : Finset T) (a b c : Forms D T K) : Prop :=
  (∀ e ∈ L, ∀ y k, coef s a b c (m e) y (low k) = 0) ∧
  (∀ e ∈ L, ∀ y, y ≠ z → ∀ k, coef s a b c (m e) y k = 0) ∧
  (∀ e ∈ L, ∀ f ∈ L, coef s a b c (m e) z (m f) = δ e f)

lemma swap (s : Finset T) (a b c : Forms D T K) (x y k : Slot D) :
    coef s a b c x y k = coef s b a c y x k := by
  unfold coef
  apply sum_congr rfl
  intro t _
  rw [mul_comm (a t x)]


lemma flipped (h : Core s a b c) : Core s b a c := by
  constructor
  · intros; rw [swap,h.right]
  · intros; rw [swap,h.left]
  · intro i hi k; rw [swap,h.gap i hi]
  · intro i j k; rw [swap,h.sym,swap]
  · intro e k; rw [swap,h.sym,h.hit e]

lemma evalPair (p t : Pair d) :
    inner (D := D) (K := K) (v (ij p).1) (v (ij p).2) t = δ p t := by
  rcases p with (⟨⟨i,j⟩,h⟩|i) <;> rcases t with (⟨⟨k,l⟩,g⟩|k)
  all_goals simp [ij,inner,cross,δ,v,low,Subtype.ext_iff]
  all_goals grind

lemma innerSym (p : Pair d) (x y : Slot D) :
    inner (K := K) x y p = inner y x p := by
  cases p <;> simp only [inner,cross] <;> ring

lemma transpose (x y k : Slot D) :
    spec (K := K) L R x y k = spec R L y x k := by
  rcases k with (i|e)
  · cases i <;> simp only [spec,cross] <;> ring
  · simp only [spec]
    rw [innerSym _ x y]
    split_ifs <;> ring

lemma evalRequestedPair (p : Pair d) (e : ↥D) :
    spec (K := K) L R (v (ij p).1) (v (ij p).2) (m e) = δ p e.val := by
  unfold m
  rw [spec, evalPair]
  simp [δ,v,z,low,m]

lemma initial (h : ∀ x y k, coef s a b c x y k = spec L R x y k) :
    Core s a b c := by
  constructor
  · intro i k; cases i <;> cases k <;> simp [h,spec,cross,δ,z,low,v]
  · intro i k; cases i <;> cases k <;> simp [h,spec,cross,δ,z,low,v]
  · intro i hi k
    rcases k with (j|e)
    · cases j <;> simp [h,spec,cross,δ,z,low,v]
    have ne : Sum.inr i ≠ e.val := by intro eq; exact hi (eq.symm ▸ e.property)
    rw [h]
    exact (evalRequestedPair (.inr i) e).trans (ite_eq_right ne)
  · intro i j k
    rcases k with (u|e)
    · cases u <;> simp [h,spec,cross,δ,z,low,v]
    simp only [h,spec]
    rw [innerSym _ (v i) (v j)]
    simp [δ,v,z,low,m]
  · intro e k
    rcases k with (u|f)
    · cases u <;> simp [h,spec,cross,δ,z,low,v,m]
    rw [h,show Sum.inr f = m f by rfl,evalRequestedPair]
    by_cases g : e = f
    · subst f; simp [δ]
    · simp [δ,m,g,show e.val ≠ f.val from fun t => g (Subtype.ext t)]

lemma tailZero (e : ↥D) (y : Slot D) (p : Pair d) :
    inner (K := K) (m e) y p = 0 := by
  cases p <;> simp [inner,cross,δ,v,low,m]

lemma rows (h : ∀ x y k, coef s a b c x y k = spec L R x y k) : Rows L s a b c := by
  refine ⟨?_,?_,?_⟩
  · intro e _ y k; cases k <;> simp [h,spec,cross,δ,z,low,v,m]
  · intro e _ y ne k
    rcases k with (i|f)
    · cases i <;> simp [h,spec,cross,δ,z,low,v,m]
    rw [h,spec,tailZero]
    simp [δ,ne,m,low,z] at *
  · intro e he f hf
    rw [h,spec,tailZero]
    simp [δ,z,low,m,hf]


-- Every requested output retains an independent coefficient after peeling.
lemma independent (h : Core s a b c) (w : Slot D → K)
    (hw : ∀ x y, ∑ k, w k * coef s a b c x y k = 0) : w = 0 := by
  have zero (e : ↥D) : w (m e) = 0 := by
    have f := hw (v (ij e.val).1) (v (ij e.val).2)
    simpa [h.hit e,δ] using f
  funext k
  rcases k with (j|e)
  · have g := hw z (low j)
    rw [Fintype.sum_sum_type] at g
    simpa [show ∀ e, w (.inr e) = 0 from zero,
      show ∀ k, coef s a b c z (low j) (.inl k) = δ j k from h.left j, δ, low] using g
  · exact zero e

theorem dimBound (h : Core s a b c) : 1 + d + D.card ≤ s.card := by
  classical
  let F : (Slot D → K) →ₗ[K] (↥s → K) :=
    { toFun := fun w t => ∑ k, w k * c t.val k
      map_add' := by intros; funext; simp [add_mul,sum_add_distrib]
      map_smul' := by intros; funext; simp only [Pi.smul_apply, RingHom.id_apply, smul_eq_mul, mul_sum, mul_assoc] }
  have inj : Function.Injective F := by
    rw [injective_iff_map_eq_zero]
    intro w hw
    apply independent h w
    intro x y
    simp only [coef,mul_sum]
    rw [sum_comm]
    apply sum_eq_zero
    intro t ht
    have e : ∑ k, w k * c t k = 0 := congrFun hw ⟨t,ht⟩
    simp only [mul_left_comm (w _) (a t x * b t y), ← mul_sum, e, mul_zero]
  have n := LinearMap.finrank_le_finrank_of_injective inj
  rw [Module.finrank_pi, Module.finrank_pi, Fintype.card_coe] at n
  simp only [Slot,Fintype.card_sum,Fintype.card_option,Fintype.card_fin,Fintype.card_coe] at n
  omega

lemma noOne (h : Core s a b c) (w u r : Slot D → K)
    (hu : ∀ x y, ∑ k, w k * coef s a b c x y k = u x * r y)
    (i : Fin d) (gap : Sum.inr i ∉ D) (hi : r (v i) ≠ 0) : w = 0 := by

  have ui : u (v i) = 0 := by
    apply (mul_eq_zero.mp _).resolve_right hi
    rw [← hu]; simp [h.gap i gap]
  have vanish (j : Fin d) : u (v j) = 0 := by
    apply (mul_eq_zero.mp _).resolve_right hi
    rw [← hu]
    simp only [h.sym j i]
    rw [hu,ui,zero_mul]
  have zero (e : ↥D) : w (m e) = 0 := by
    have t := hu (v (ij e.val).1) (v (ij e.val).2)
    simpa [h.hit e,δ,vanish] using t
  have l (j : Option (Fin d)) : w (low j) = u z * r (low j) := by
    have e := hu z (low j)
    rw [Fintype.sum_sum_type] at e
    simpa [show ∀ e, w (.inr e) = 0 from zero,
      show ∀ k, coef s a b c z (low j) (.inl k) = δ j k from h.left j, δ, low] using e
  have g := hu (v i) z
  rw [Fintype.sum_sum_type] at g
  have ri : w (v i) = u (v i) * r z := by
    simpa [show ∀ e, w (.inr e) = 0 from zero,
      show ∀ k, coef s a b c (v i) z (.inl k) = δ (some i) k from h.right (some i),
      δ, v, low] using g
  have uz : u z = 0 := by
    rw [ui,zero_mul] at ri
    exact (mul_eq_zero.mp ((l (some i)).symm.trans ri)).resolve_right hi
  funext k
  rcases k with (j|e)
  · exact (l j).trans (by rw [uz,zero_mul]; rfl)
  · exact zero e

theorem coreBound (i : Fin d) (gap : Sum.inr i ∉ D) (h : Core s a b c) :
    2 + d + D.card ≤ s.card := by
  classical
  have pivot : ∃ p ∈ s, b p (v i) ≠ 0 := by
    by_contra! none
    have w := h.left (some i) (some i)
    have empty : coef s a b c z (v i) (v i) = 0 :=
      sum_eq_zero fun t ht => by rw [none t ht,mul_zero,zero_mul]
    have bad : (0 : K) = 1 := empty.symm.trans (w.trans (ite_eq_left rfl))
    exact zero_ne_one bad
  obtain ⟨p,hp,hi⟩ := pivot
  let F : (Slot D → K) →ₗ[K] (↥(s.erase p) → K) :=
    { toFun := fun w t => ∑ k, w k * c t.val k
      map_add' := by intros; funext; simp [add_mul,sum_add_distrib]
      map_smul' := by intros; funext; simp only [Pi.smul_apply, RingHom.id_apply, smul_eq_mul, mul_sum, mul_assoc] }
  have inj : Function.Injective F := by
    rw [injective_iff_map_eq_zero]
    intro w hw
    apply noOne h w (fun x => a p x * ∑ k, w k * c p k) (b p) _ i gap hi
    intro x y
    simp only [coef,mul_sum]
    rw [sum_comm, sum_eq_single_of_mem p hp]
    · simp only [sum_mul]
      apply sum_congr rfl
      intros; ring
    · intro t ht ne
      have e : ∑ k, w k * c t k = 0 := congrFun hw ⟨t,mem_erase.mpr ⟨ne,ht⟩⟩
      simp only [mul_left_comm (w _) (a t x * b t y), ← mul_sum, e, mul_zero]
  have n := LinearMap.finrank_le_finrank_of_injective inj
  rw [Module.finrank_pi, Module.finrank_pi, Fintype.card_coe, card_erase_of_mem hp] at n

  simp only [Slot,Fintype.card_sum,Fintype.card_option,Fintype.card_fin,Fintype.card_coe] at n
  omega

def cancel (a : Forms D T K) (p : T) (e : ↥D) : Forms D T K :=
  fun t x => a t x - a p x / a p (m e) * a t (m e)

lemma elim [DecidableEq T] (e : ↥D) (p : T) (hp : p ∈ s) (hn : a p (m e) ≠ 0)
    (x y k : Slot D) :
    coef (s.erase p) (cancel a p e) b c x y k = coef s a b c x y k -
      a p x / a p (m e) * coef s a b c (m e) y k := by
  unfold coef
  let f := fun t => cancel a p e t x * b t y * c t k
  have hz : f p = 0 := by simp [f,cancel,hn]
  have total := add_sum_erase s f hp
  rw [hz,zero_add] at total
  rw [total,mul_sum,← sum_sub_distrib]
  apply sum_congr rfl
  intro t _
  dsimp [f,cancel]
  ring

-- Cancel one product per independent mixed input on the left. All other
-- left pivots and all right pivots survive, including those on the same pair.
lemma peel (h : Core s a b c) (ha : Rows L s a b c) (hb : Rows R s b a c) :
    ∃ s' : Finset T, ∃ a', Core s' a' b c ∧ Rows R s' b a' c ∧ s'.card + L.card = s.card := by
  classical
  induction L using Finset.induction_on generalizing a s with
  | empty => exact ⟨s,a,h,hb,by simp⟩
  | @insert e L he ih =>
    have he' := mem_insert_self e L
    have pivot : ∃ p ∈ s, a p (m e) ≠ 0 := by
      by_contra! bad
      have u : coef s a b c (m e) z (m e) = 0 :=
        sum_eq_zero fun t ht => by rw [bad t ht,zero_mul,zero_mul]
      rw [ha.2.2 e he' e he'] at u
      simp [δ] at u
    obtain ⟨p,hp,hn⟩ := pivot
    have keep (x y k : Slot D) (hy : y ≠ z) :
        coef (s.erase p) (cancel a p e) b c x y k = coef s a b c x y k := by
      rw [elim e p hp hn,ha.2.1 e he' y hy,mul_zero,sub_zero]
    have base (x y : Slot D) (k : Option (Fin d)) :
        coef (s.erase p) (cancel a p e) b c x y (low k) = coef s a b c x y (low k) := by
      rw [elim e p hp hn,ha.1 e he',mul_zero,sub_zero]
    have core : Core (s.erase p) (cancel a p e) b c := by
      constructor
      · intros; rw [base,h.left]
      · intros; rw [base,h.right]
      · intro i g k; rw [keep _ _ _ (by simp [v,z,low]),h.gap i g]
      · intro i j k; rw [keep _ _ _ (by simp [v,z,low]),keep _ _ _ (by simp [v,z,low]),h.sym]
      · intro f k; rw [keep _ _ _ (by simp [v,z,low]),h.hit f]
    have l : Rows L (s.erase p) (cancel a p e) b c := by
      refine ⟨?_,?_,?_⟩
      · intro f hf y k; rw [base,ha.1 f (mem_insert_of_mem hf)]
      · intro f hf y hy k; rw [keep _ _ _ hy,ha.2.1 f (mem_insert_of_mem hf) y hy]
      · intro f hf g hg
        have ne : e ≠ g := by rintro rfl; contradiction
        rw [elim e p hp hn,ha.2.2 e he' g (mem_insert_of_mem hg),
          ha.2.2 f (mem_insert_of_mem hf) g (mem_insert_of_mem hg)]
        simp [δ,ne]
    have r : Rows R (s.erase p) b (cancel a p e) c := by
      have aux (f : ↥D) (x k : Slot D) :
          coef (s.erase p) b (cancel a p e) c (m f) x k = coef s b a c (m f) x k := by
        rw [swap,keep _ _ _ (by simp [m,z,low]),swap]
      unfold Rows at hb ⊢
      simpa only [aux] using hb
    obtain ⟨s',a',ch,cr,sz⟩ := ih core l r
    refine ⟨s',a',ch,cr,?_⟩
    rw [card_insert_of_notMem he,← Nat.add_assoc,sz,card_erase_add_one hp]


def fee (D : Finset (Pair d)) : ℕ := if ∀ i : Fin d, Sum.inr i ∈ D then 0 else 1

def cost (D : Finset (Pair d)) (L R : Finset ↥D) :=
  1 + d + D.card + fee D + L.card + R.card

theorem bound {r : ℕ} (plan : Plan K L R r) : cost D L R ≤ r := by
  obtain ⟨T,inst,a,b,c,rfl,h⟩ := plan
  have hb : Rows R univ b a c := rows (by intros; rw [swap,h,transpose])
  obtain ⟨s',a',ch,cr,sz⟩ := peel (initial h) (rows h) hb
  obtain ⟨s'',_,ch',_,sz'⟩ := peel (flipped ch) cr (R := ∅) (by simp [Rows])

  rw [card_univ] at sz
  unfold cost fee
  split
  next => have := dimBound ch'; omega
  next g =>
    push Not at g
    obtain ⟨i,hi⟩ := g
    have := coreBound i hi ch'
    omega

-- A coefficient matrix available through linear postprocessing.
def Can {T : Type} [Fintype T] (a b : Forms D T K) (f : Slot D → Slot D → K) : Prop :=
  ∃ w : T → K, ∀ x y, ∑ t, a t x * b t y * w t = f x y

section
variable [Fintype T] {a b : Forms D T K} {f g : Slot D → Slot D → K}

lemma useTerm (a b : Forms D T K) (u : T) : Can a b (fun x y => a u x * b u y) := by
  classical
  refine ⟨fun t => if t = u then 1 else 0, ?_⟩
  intro x y
  simp [mul_ite]

lemma zeroTerm (a b : Forms D T K) : Can a b (fun _ _ => 0) := by
  exact ⟨fun _ => 0, by simp⟩

lemma add (hf : Can a b f) (hg : Can a b g) : Can a b (fun x y => f x y + g x y) := by
  obtain ⟨u,hu⟩ := hf
  obtain ⟨w,hw⟩ := hg
  exact ⟨fun t => u t + w t, fun x y => by simp only [mul_add,sum_add_distrib,hu,hw]⟩

lemma sub (hf : Can a b f) (hg : Can a b g) : Can a b (fun x y => f x y - g x y) := by
  obtain ⟨u,hu⟩ := hf
  obtain ⟨w,hw⟩ := hg
  exact ⟨fun t => u t - w t, fun x y => by simp only [mul_sub,sum_sub_distrib,hu,hw]⟩

lemma total {I : Type} [Fintype I] (F : I → Slot D → Slot D → K) (hf : ∀ i, Can a b (F i)) :
    Can a b (fun x y => ∑ i, F i x y) := by
  choose w hw using hf
  refine ⟨fun t => ∑ i, w i t, ?_⟩
  intro x y
  simp only [mul_sum]
  rw [sum_comm]
  simp only [hw]

lemma unscale (hf : Can a b f) (k : K) (hk : k ≠ 0)
    (eq : ∀ x y, f x y = g x y * k) : Can a b g := by
  obtain ⟨w,h⟩ := hf
  refine ⟨fun t => w t / k, ?_⟩
  intro x y
  simp only [div_eq_mul_inv, ← mul_assoc, ← sum_mul, h, eq, mul_inv_cancel_right₀ hk]

end


-- Add the active second-order terms once the value, first derivatives
-- and all requested quadratic forms are available.
abbrev Wire (X : Type) (L R : Finset ↥D) := X ⊕ ↥L ⊕ ↥R
variable {X : Type} [Fintype X]

def left (f : Forms D X K) (L R : Finset ↥D) : Forms D (Wire X L R) K
  | .inl r => f r
  | .inr (.inl e) => fun x => δ x (m e.val)
  | .inr (.inr _) => fun x => δ x z

def right (f : Forms D X K) (L R : Finset ↥D) : Forms D (Wire X L R) K
  | .inl r => f r
  | .inr (.inl _) => fun y => δ y z
  | .inr (.inr e) => fun y => δ y (m e.val)

abbrev Ready (f : Forms D X K) (L R : Finset ↥D) (g : Slot D → Slot D → K) :=
  Can (left f L R) (right f L R) g

lemma sample (f : Forms D X K) (L R : Finset ↥D) (r : X) :
    Ready f L R (fun x y => f r x * f r y) :=
  useTerm (left f L R) (right f L R) (.inl r)

lemma finish (f : Forms D X K) (L R : Finset ↥D)
    (cnt : Fintype.card X = 1+d+D.card+fee D)
    (h0 : Ready f L R (fun x y => δ x z * δ y z))
    (h1 : ∀ i, Ready f L R (cross z (v i)))
    (hQ : ∀ e ∈ D, Ready f L R (fun x y => inner x y e)) :
    Plan K L R (cost D L R) := by
  have hall (k : Slot D) : Ready f L R (fun x y => spec L R x y k) := by
    rcases k with (j|e)
    · cases j
      · exact h0
      · apply h1
    · apply add (add (hQ e.val e.property) ?_) ?_
      · by_cases he : e ∈ L
        · simp only [he,↓reduceIte]
          exact useTerm (left f L R) (right f L R) (.inr (.inl ⟨e,he⟩))
        · simp only [he,↓reduceIte]
          exact zeroTerm _ _
      · by_cases he : e ∈ R
        · simp only [he,↓reduceIte]
          exact useTerm (left f L R) (right f L R) (.inr (.inr ⟨e,he⟩))
        · simp only [he,↓reduceIte]
          exact zeroTerm _ _
  unfold Ready Can at hall
  choose w hw using hall
  refine ⟨Wire X L R, inferInstance, left f L R, right f L R, fun t k => w k t, ?_, ?_⟩
  · simp only [Wire,Fintype.card_sum,Fintype.card_coe,cnt,cost]
    omega
  · exact fun x y k => hw k x y

-- All diagonals are available. Off-diagonal requests may be arbitrarily sparse.
def polar : Forms D (Slot D) K
  | .inl none => fun x => δ x z
  | .inl (some i) => fun x => δ x z + δ x (v i)
  | .inr p => match p.val with
    | .inl e => fun x => δ x (v e.val.1) + δ x (v e.val.2)
    | .inr i => fun x => δ x (v i)

theorem upperDiag (L R : Finset ↥D) (allD : ∀ i : Fin d, Sum.inr i ∈ D) :
    Plan K L R (cost D L R) := by
  have step := sample (K := K) polar L R
  have sq (i : Fin d) : Ready (K := K) polar L R (fun x y => δ x (v i) * δ y (v i)) :=
    step (m ⟨.inr i,allD i⟩)
  apply finish polar L R
  · simp [Slot,fee,allD,Pair]
    omega
  · exact step z
  · intro i
    apply unscale (sub (sub (step (v i)) (step z)) (sq i)) 1 one_ne_zero
    intro x y
    simp only [polar,cross,v,low,z]
    ring
  · rintro (e|i) he
    · apply unscale (sub (sub (step (m ⟨.inl e, he⟩)) (sq e.val.1)) (sq e.val.2)) 1 one_ne_zero
      intro x y
      simp only [polar,inner,cross]
      ring
    · exact sq i


-- All off-diagonals are present, some diagonal is missing. Share signed samples.
def allOn (x : Slot D) : K := δ x z + ∑ i : Fin d, δ x (v i)

def signRow : Option (Slot D) → Slot D → K
  | none => fun x => δ x z
  | some (.inl none) => allOn
  | some (.inl (some i)) => fun x => allOn x - 2 * δ x (v i)
  | some (.inr p) => match p.val with
    | .inl e => fun x => allOn x - 2 * δ x (v e.val.1) - 2 * δ x (v e.val.2)
    | .inr i => fun x => δ x (v i)

lemma offSum (i : Fin d) (x y : Slot D) :
    (∑ j : Fin d, if j = i then 0 else cross (v i) (v j) x y : K) =
    δ x (v i) * (allOn y - δ y z) + (allOn x - δ x z) * δ y (v i) -
      cross (v i) (v i) x y := by
  have aux (j : Fin d) :
      (if j = i then 0 else cross (v i) (v j) x y : K) =
      cross (v i) (v j) x y - (if j = i then cross (v i) (v i) x y else 0) := by
    split <;> simp_all
  simp only [aux,sum_sub_distrib,sum_ite_eq',mem_univ,↓reduceIte,allOn,add_sub_cancel_left]
  simp only [cross,sum_add_distrib,mul_sum,sum_mul]


theorem upperOff (L R : Finset ↥D) (h2 : (2 : K) ≠ 0)
    (allE : ∀ e : Edge d, Sum.inl e ∈ D)
    (missing : ¬ ∀ i : Fin d, Sum.inr i ∈ D) :
    Plan K L R (cost D L R) := by
  have step := sample (K := K) signRow L R
  have mixed (e : Edge d) :
      Ready (K := K) signRow L R (cross (v e.val.1) (v e.val.2)) := by
    apply unscale (add (sub (sub (step (some (m ⟨.inl e, allE e⟩))) (step (some (v e.val.1))))
      (step (some (v e.val.2)))) (step (some z))) (2*2) (mul_ne_zero h2 h2)
    intro x y
    simp only [signRow,cross,v,low]
    ring
  have off (i j : Fin d) : Ready (K := K) signRow L R
      (fun x y => if j = i then 0 else cross (v i) (v j) x y) := by
    rcases lt_trichotomy i j with lt|eq|gt
    · simp only [ne_of_gt lt,↓reduceIte]
      exact mixed ⟨(i,j),lt⟩
    · subst j
      simp only [↓reduceIte]
      exact zeroTerm _ _
    · simp only [ne_of_lt gt,↓reduceIte]
      have e : (cross (v i) (v j) : Slot D → Slot D → K) = cross (v j) (v i) := by
        funext x y; unfold cross; ring
      rw [e]
      exact mixed ⟨(j,i),gt⟩
  apply finish signRow L R
  · simp only [Slot,Fintype.card_option,Fintype.card_sum,Fintype.card_fin,Fintype.card_coe,
      fee,missing,↓reduceIte]
    omega
  · exact step none
  · intro i
    have rest := total _ (off i)
    apply unscale (sub (sub (sub (step (some z)) (step (some (v i)))) rest) rest) 2 h2
    intro x y
    simp only [offSum]
    simp only [signRow,v,z,low,cross]
    ring
  · rintro (e|i) he
    · exact mixed e
    · exact step (some (m ⟨.inr i,he⟩))

-- Exact when either family of second-order coordinates is complete.
theorem minimum (L R : Finset ↥D) (h2 : (2 : K) ≠ 0)
    (cover : (∀ i : Fin d, Sum.inr i ∈ D) ∨ (∀ e : Edge d, Sum.inl e ∈ D)) :
    IsLeast {r | Plan K L R r} (cost D L R) := by
  refine ⟨?_,fun _ p => bound p⟩
  by_cases allD : ∀ i : Fin d, Sum.inr i ∈ D
  · exact upperDiag L R allD
  · exact upperOff L R h2 (cover.resolve_left allD) allD

theorem allDiagonals (K : Type) [Field K] (L R : Finset ↥D)
    (diag : ∀ i : Fin d, Sum.inr i ∈ D) :
    IsLeast {r | Plan K L R r} (1+d+D.card+L.card+R.card) := by
  have hl : IsLeast {r | Plan K L R r} (cost D L R) :=
    ⟨upperDiag L R diag,fun _ p => bound p⟩
  have noFee : fee D = 0 := by unfold fee; rw [ite_eq_left diag]
  simpa only [cost,noFee,Nat.add_zero] using hl

theorem fullHessian (d : ℕ) (K : Type) [Field K] :
    IsLeast {r | Plan (D := (univ : Finset (Pair d))) K univ univ r}
      (1 + d + 3 * (d.choose 2 + d)) := by
  have h := allDiagonals (D := (univ : Finset (Pair d))) K univ univ (by simp)
  simp only [card_univ,Fintype.card_coe,Pair,Fintype.card_sum,Fintype.card_fin,edgeCard] at h
  convert h using 1
  omega

end Archive.Hessian
