module
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Linarith

@[expose] public section
namespace Archive.Triangle
variable {K : Type} [Field K] (w : ℕ → ℕ → K)

def ratio (i j : ℕ) : K :=
  w (i+1) (j+1) * w i j / (w i (j+1) * w (i+1) j)

def scale : ℕ → K
  | 0 => 1
  | 1 => 1
  | k+2 => ratio w 0 k * scale (k+1) ^ 2 / scale k

def Balanced (n : ℕ) : Prop :=
  ∀ i j, i+j+2 < n → ratio w i j = ratio w 0 (i+j)

def Split (n : ℕ) : Prop :=
  ∃ x y z : ℕ → K, ∀ i j, i+j < n → w i j = x i * y j * z (i+j)

variable {n : ℕ} (hw : ∀ i j, i+j < n → w i j ≠ 0)
include hw

lemma scale_ne (k : ℕ) (h : k < n) : scale w k ≠ 0 := by
  induction k using Nat.strong_induction_on with
  | h k ih =>
    match k with
    | 0 | 1 => simp [scale]
    | k+2 =>
      rw [scale]
      exact div_ne_zero (mul_ne_zero
        (div_ne_zero (mul_ne_zero (hw _ _ (by omega)) (hw _ _ (by omega)))
          (mul_ne_zero (hw _ _ (by omega)) (hw _ _ (by omega))))
        (pow_ne_zero _ (ih (k+1) (by omega) (by omega)))) (ih k (by omega) (by omega))

theorem criterion : Balanced w n ↔ Split w n := by
  constructor
  · intro h
    refine ⟨fun i => w i 0 / scale w i, fun j => w 0 j / (scale w j * w 0 0), scale w, ?_⟩
    intro i j hij
    have h0 := hw 0 0 (by omega)
    induction i generalizing j with
    | zero =>
      have hj := scale_ne w hw j (by omega)
      simp only [Nat.zero_add, scale]
      field_simp
    | succ i hi =>
      induction j with
      | zero =>
        have hx := scale_ne w hw (i+1) (by omega)
        simp only [Nat.add_zero, scale]
        field_simp
      | succ j hj =>
        have h1 := hi j (by omega)
        have h2 := hi (j+1) (by omega)
        have h3 := hj (by omega)
        have hr := h i j (by omega)
        have hs : scale w (i+j+2) = ratio w i j * scale w (i+j+1)^2 / scale w (i+j) := by
          rw [scale, hr]
        rw [show i.succ+j.succ = i+j+2 by omega, hs]
        rw [show i.succ+j = i+j+1 by omega] at h3
        have ht := hw i j (by omega)
        have hu := hw (i+1) j (by omega)
        have hv := hw i (j+1) (by omega)
        have hz := scale_ne w hw (i+j) (by omega)
        have hz' := scale_ne w hw (i+j+1) (by omega)
        have step : w (i+1) (j+1) = ratio w i j * w i (j+1) * w (i+1) j / w i j := by
          unfold ratio
          field_simp
        rw [step, h1, h2, h3]
        have ha := hw i 0 (by omega)
        have hb := hw 0 j (by omega)
        have ha' := scale_ne w hw i (by omega)
        have hb' := scale_ne w hw j (by omega)
        simp only [← Nat.add_assoc]
        field_simp
  · rintro ⟨x,y,z,h⟩
    have eq : ∀ i j, i+j+2 < n →
        ratio w i j = z (i+j+2) * z (i+j) / z (i+j+1)^2 := by
      intro i j hij
      have hx := hw i (j+1) (by omega)
      have hy := hw (i+1) j (by omega)
      rw [h _ _ (by omega)] at hx hy
      simp only [ne_eq, mul_eq_zero, not_or] at hx hy
      obtain ⟨⟨hxi,hyj'⟩,_⟩ := hx
      obtain ⟨⟨hxi',hyj⟩,_⟩ := hy
      unfold ratio
      rw [h _ _ (by omega), h i j (by omega), h i (j+1) (by omega), h (i+1) j (by omega)]
      rw [show i+1+(j+1) = i+j+2 by omega, show i+1+j = i+j+1 by omega, ← Nat.add_assoc]
      field_simp
    intro i j hij
    rw [eq i j hij, eq 0 (i+j) (by omega), Nat.zero_add]

omit hw in
theorem cross (a b c d u v : K) :
    (a+v*b)*(c+u*d)-a*c-u*v*(b*d) = u*a*d+v*b*c := by ring

-- The residual rank-one equation is cubic even over small fields.
def residual (A B P Q u v a b c d t : K) : K :=
  let x := A*t+P
  let y := B*t+Q
  x*(x*y+v*t+b) - (x*y+u*t+a)*y - (c*t+d)

omit hw in
theorem atMostThree (A B P Q u v a b c d i j k l : K)
    (ha : A ≠ 0) (hb : B ≠ 0) (hab : A ≠ B)
    (hi : residual A B P Q u v a b c d i = 0)
    (hj : residual A B P Q u v a b c d j = 0)
    (hk : residual A B P Q u v a b c d k = 0)
    (hl : residual A B P Q u v a b c d l = 0)
    (hij : i ≠ j) (hik : i ≠ k) (hjk : j ≠ k) :
    l = i ∨ l = j ∨ l = k := by
  by_contra! hn
  let f := residual A B P Q u v a b c d
  have key : (i-j)*(i-k)*(i-l)*(j-k)*(j-l)*(k-l)*(A*B*(A-B)) =
      (j-k)*(j-l)*(k-l)*f i - (i-k)*(i-l)*(k-l)*f j +
      (i-j)*(i-l)*(j-l)*f k - (i-j)*(i-k)*(j-k)*f l := by
    unfold f residual
    ring
  unfold f at key
  rw [hi,hj,hk,hl] at key
  simp [sub_eq_zero, hij,hik,hjk, Ne.symm hn.1, Ne.symm hn.2.1, Ne.symm hn.2.2,
        ha,hb,hab] at key

end Archive.Triangle
