module
public import Proofs.JetLower

@[expose] public section
namespace Archive.JetUpper
open Archive.Jet Finset
variable {d : ℕ} {K T : Type} [Field K] {L R : Finset (Edge d)}

-- A coefficient matrix available through linear postprocessing.
def Can {T : Type} [Fintype T] (a b : Forms d T K) (f : Slot d → Slot d → K) : Prop :=
  ∃ w : T → K, ∀ x y, ∑ t, a t x * b t y * w t = f x y

section
variable [Fintype T] {a b : Forms d T K} {f g : Slot d → Slot d → K}

lemma useTerm (a b : Forms d T K) (u : T) : Can a b (fun x y => a u x * b u y) := by
  classical
  refine ⟨fun t => if t = u then 1 else 0, ?_⟩
  intro x y
  simp [mul_ite]

lemma zeroTerm (a b : Forms d T K) : Can a b (fun _ _ => 0) := by
  exact ⟨fun _ => 0, by simp⟩

lemma add (hf : Can a b f) (hg : Can a b g) : Can a b (fun x y => f x y + g x y) := by
  obtain ⟨u,hu⟩ := hf
  obtain ⟨w,hw⟩ := hg
  exact ⟨fun t => u t + w t, fun x y => by simp only [mul_add,sum_add_distrib,hu,hw]⟩

lemma sub (hf : Can a b f) (hg : Can a b g) : Can a b (fun x y => f x y - g x y) := by
  obtain ⟨u,hu⟩ := hf
  obtain ⟨w,hw⟩ := hg
  exact ⟨fun t => u t - w t, fun x y => by simp only [mul_sub,sum_sub_distrib,hu,hw]⟩

lemma total {I : Type} [Fintype I] (F : I → Slot d → Slot d → K) (hf : ∀ i, Can a b (F i)) :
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

-- The common value product, the empty flip, single flips, pair flips,
-- and one extra product per active mixed coordinate on either side.
abbrev Wire (L R : Finset (Edge d)) := Option (Slot d) ⊕ ↥L ⊕ ↥R

def allOn (x : Slot d) : K := δ x z + ∑ i : Fin d, δ x (v i)

def signRow : Option (Slot d) → Slot d → K
  | none => fun x => δ x z
  | some (.inl none) => allOn
  | some (.inl (some i)) => fun x => allOn x - 2 * δ x (v i)
  | some (.inr e) => fun x => allOn x - 2 * δ x (v e.val.1) - 2 * δ x (v e.val.2)

def left (L R : Finset (Edge d)) : Forms d (Wire L R) K
  | .inl r => signRow r
  | .inr (.inl e) => fun x => δ x (m e.val)
  | .inr (.inr _) => fun x => δ x z

def right (L R : Finset (Edge d)) : Forms d (Wire L R) K
  | .inl r => signRow r
  | .inr (.inl _) => fun y => δ y z
  | .inr (.inr e) => fun y => δ y (m e.val)

abbrev Ready (L R : Finset (Edge d)) (f : Slot d → Slot d → K) :=
  Can (left L R) (right L R) f

lemma sample (r : Option (Slot d)) :
    Ready L R (fun x y => signRow r x * signRow r y : Slot d → Slot d → K) :=
  useTerm (left L R) (right L R) (.inl r)

variable (L R) (h2 : (2 : K) ≠ 0)
include h2

lemma mixed (e : Edge d) :
    Ready L R (cross (v e.val.1) (v e.val.2) : Slot d → Slot d → K) := by
  have step := sample (K := K) (L := L) (R := R)
  apply unscale (add (sub (sub (step (some (m e))) (step (some (v e.val.1))))
    (step (some (v e.val.2)))) (step (some z))) (2*2) (mul_ne_zero h2 h2)
  intro x y
  simp only [signRow,cross,v,low]
  ring

lemma off (i j : Fin d) :
    Ready L R (fun x y => if j = i then 0 else cross (v i) (v j) x y : Slot d → Slot d → K) := by
  rcases lt_trichotomy i j with lt|eq|gt
  · simp only [ne_of_gt lt,↓reduceIte]
    exact mixed L R h2 ⟨(i,j),lt⟩
  · subst j
    simp only [↓reduceIte]
    exact zeroTerm _ _
  · simp only [ne_of_lt gt,↓reduceIte]
    have e : (cross (v i) (v j) : Slot d → Slot d → K) = cross (v j) (v i) := by
      funext x y; unfold cross; ring
    rw [e]
    exact mixed L R h2 ⟨(j,i),gt⟩

omit h2 in
lemma offSum (i : Fin d) (x y : Slot d) :
    (∑ j : Fin d, if j = i then 0 else cross (v i) (v j) x y : K) =
    δ x (v i) * (allOn y - δ y z) + (allOn x - δ x z) * δ y (v i) -
      cross (v i) (v i) x y := by
  have aux (j : Fin d) :
      (if j = i then 0 else cross (v i) (v j) x y : K) =
      cross (v i) (v j) x y - (if j = i then cross (v i) (v i) x y else 0) := by
    split <;> simp_all
  simp only [aux,sum_sub_distrib,sum_ite_eq',mem_univ,↓reduceIte,allOn,add_sub_cancel_left]
  simp only [cross,sum_add_distrib,mul_sum,sum_mul]

lemma first (i : Fin d) : Ready L R (cross z (v i) : Slot d → Slot d → K) := by
  have step := sample (K := K) (L := L) (R := R)
  have rest := total _ (off L R h2 i)
  apply unscale (sub (sub (sub (step (some z)) (step (some (v i)))) rest) rest) 2 h2
  intro x y
  simp only [offSum]
  simp only [signRow,v,z,low,cross]
  ring


lemma ready (k : Slot d) : Ready L R (fun x y => spec (K := K) L R x y k) := by
  rcases k with (_|e)
  · rename_i j
    cases j with
    | none => exact sample none
    | some i => exact first L R h2 i
  · apply add (add (mixed L R h2 e) ?_) ?_
    · by_cases he : e ∈ L
      · simp only [he,↓reduceIte]
        exact useTerm (left L R) (right L R) (.inr (.inl ⟨e,he⟩))
      · simp only [he,↓reduceIte]
        exact zeroTerm _ _
    · by_cases he : e ∈ R
      · simp only [he,↓reduceIte]
        exact useTerm (left L R) (right L R) (.inr (.inr ⟨e,he⟩))
      · simp only [he,↓reduceIte]
        exact zeroTerm _ _

theorem upper : Plan K L R (2 + d + d.choose 2 + L.card + R.card) := by
  have H := ready L R h2
  unfold Ready Can at H
  choose w hw using H
  refine ⟨Wire L R, inferInstance, left L R, right L R, fun t k => w k t, ?_, ?_⟩
  · simp only [Wire,Slot,Fintype.card_sum,Fintype.card_option,Fintype.card_fin,
      Fintype.card_coe,edgeCard]
    omega
  · exact fun x y k => hw k x y

theorem minimum (hd : 0 < d) :
    IsLeast {r | Plan K L R r} (2 + d + d.choose 2 + L.card + R.card) :=
  ⟨upper L R h2,fun _ p => Archive.JetLower.bound hd p⟩

theorem affine (hd : 0 < d) :
    IsLeast {r | Plan (d := d) K ∅ ∅ r} (2 + d + d.choose 2) := by
  simpa using minimum (d := d) ∅ ∅ h2 hd

theorem full (hd : 0 < d) :
    IsLeast {r | Plan (d := d) K univ univ r} (2 + d + 3 * d.choose 2) := by
  have h := minimum (d := d) univ univ h2 hd
  rw [card_univ,edgeCard] at h
  convert h using 1
  omega

end Archive.JetUpper
