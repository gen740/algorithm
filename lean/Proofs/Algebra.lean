module
public import Mathlib.Tactic.LinearCombination
public import Mathlib.Tactic.FieldSimp
public import Mathlib.RingTheory.Coprime.Basic
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Linarith

public section
namespace Archive

-- Each input tuple here is one summand of an ordered matrix dot product.
theorem scaled {K : Type} [Field K] [CharZero K]
    (a b c d e f g h s t : K) (hs : s ≠ 0) (ht : t ≠ 0) :
    let p := a*e
    let u := (s*b+t*c)*(s*f+t*g)
    let v := (s*b-t*c)*(s*f-t*g)
    let w := (a+s*b+t*c)*(e+s*f+t*g)-u
    let z := (a+s*b-t*c)*(e+s*f-t*g)-v
    (w+z-2*p)/(2*s) = b*e+a*f ∧ (w-z)/(2*t) = c*e+a*g ∧
    a*h+d*e+(u-v)/(2*s*t) = a*h+d*e+b*g+c*f ∧
    ((w-p)+(z-p))/(2*s) = b*e+a*f ∧ ((w-p)-(z-p))/(2*t) = c*e+a*g := by
  dsimp
  refine ⟨?_,?_,?_,?_,?_⟩ <;> field_simp <;> ring

theorem operations (V S C : ℤ) :
    (9*V + (9*V-4*C)) - (7*V+(4*S+6*C)+(7*V+4*S+C)) = 4*V-8*S-11*C := by ring

theorem threshold (n : ℕ) :
    4*(n:ℤ)^3 - 8*(2*(n:ℤ)^2) - 11*(n:ℤ)^2 > 0 ↔ n ≥ 7 := by
  rw [show 4*(n:ℤ)^3 - 8*(2*(n:ℤ)^2) - 11*(n:ℤ)^2 =
        (n:ℤ)^2 * (4*n-27) by ring]
  constructor
  · intro h
    by_contra hn
    exact (not_lt_of_ge (mul_nonpos_of_nonneg_of_nonpos (sq_nonneg _) (by omega))) h
  · intro h
    exact mul_pos (pow_pos (by omega) _) (by omega)

-- Basis (1, x+y, x-y, xy) where x² = y² = D.
theorem dyadic {K : Type} [CommRing K] (D a b c d e f g h : K) :
    let p := a*e
    let q := b*f
    let r := c*g
    let t := d*h
    let u := (a+d)*(e+h)-p-t
    let v := (a+D*d+b)*(e+D*h+f)
    let w := (a-D*d+c)*(e-D*h+g)
    let s := p+D^2*t
    s+2*D*(q+r) = a*e + 2*D*b*f + 2*D*c*g + D^2*d*h ∧
    v-q-s-D*u = a*f+b*e+D*(b*h+d*f) ∧ w-r-s+D*u = a*g+c*e-D*(c*h+d*g) ∧
    u+2*(q-r) = a*h+d*e+2*b*f-2*c*g := by
  dsimp
  refine ⟨?_,?_,?_,?_⟩ <;> ring

theorem discriminant {K : Type} [CommRing K] (a b c d : K) :
    let D := (a+d)^2-4*(a*d-b*c)
    (a-d)^2+(2*b)*(2*c) = D ∧
    (a-d)*(2*b)+(2*b)*(d-a) = 0 ∧
    (2*c)*(a-d)+(d-a)*(2*c) = 0 ∧
    (2*c)*(2*b)+(d-a)^2 = D := by
  dsimp
  refine ⟨?_,?_,?_,?_⟩ <;> ring

-- Common hyperplane after integral changes of coordinates, shared by both slices.
theorem integerCube (d : ℤ) (u v w z : Fin 2 → ℤ)
    (H : ∀ i, u i + d*z i = 0) (a b c e : ℤ) :
    let p := a*e
    let q := b*c
    let r := (b-d*a)*(c+e)
    ∀ i, (v i+d*z i)*p+(w i-z i)*q+z i*r =
         u i*(a*c)+v i*(a*e)+w i*(b*c)+z i*(b*e) := by
  intro p q r i
  have h : u i = -(d*z i) := eq_neg_of_add_eq_zero_left (H i)
  rw [h]
  unfold p q r
  ring

theorem twoProductScale (m a b c : ℤ) (h : IsCoprime a b)
    (hc : m ∣ c*a) (hd : m ∣ c*b) : m ∣ c := by
  obtain ⟨x,y,hxy⟩ := h
  rw [show c = x*(c*a)+y*(c*b) by linear_combination -c*hxy]
  obtain ⟨i,hi⟩ := hc
  obtain ⟨j,hj⟩ := hd
  exact ⟨x*i+y*j, by rw [hi,hj]; ring⟩

end Archive
