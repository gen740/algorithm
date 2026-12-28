module
public import Mathlib.Algebra.GCDMonoid.IntegrallyClosed
public import Mathlib.FieldTheory.SplittingField.Construction
public import Mathlib.FieldTheory.Finite.Basic
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.Ring

public section
namespace Archive.Observations
open Polynomial

noncomputable def rational (p : ℤ[X]) := p.map (algebraMap ℤ ℚ)
noncomputable def shifted (p : ℤ[X]) := (rational p).comp (X - C (1/2))

theorem separate (p : ℤ[X]) (hp : p.Monic) : IsCoprime (rational p) (shifted p) := by
  rw [isCoprime_iff_aeval_ne_zero]
  intro A _ _ _ a
  by_contra! hn
  obtain ⟨h,g⟩ := hn
  unfold shifted rational at g
  unfold rational at h
  rw [aeval_map_algebraMap] at h
  rw [aeval_comp, map_sub, aeval_X, aeval_C, aeval_map_algebraMap] at g
  have hi : IsIntegral ℤ a := ⟨p,hp,h⟩
  have hj : IsIntegral ℤ (a - algebraMap ℚ A (1/2)) := ⟨p,hp,g⟩
  have hk := hi.sub hj
  rw [sub_sub_cancel, isIntegral_algebraMap_iff] at hk
  obtain ⟨z,hz⟩ := IsIntegrallyClosed.isIntegral_iff.mp hk
  have hz' : (z:ℚ) * 2 = 1 := by
    rw [eq_div_iff (by decide : (2:ℚ) ≠ 0)] at hz
    simpa using hz
  have : z * 2 = (1:ℤ) := by exact_mod_cast hz'
  omega

-- Observations as congruence classes modulo the two translated polynomials.
theorem recover (p : ℤ[X]) (hp : p.Monic) (f g : ℚ[X])
    (hf : f.natDegree < 2*p.natDegree) (hg : g.natDegree < 2*p.natDegree)
    (h : rational p ∣ f-g) (k : shifted p ∣ f-g) : f = g := by
  have d : (rational p).natDegree = p.natDegree :=
    natDegree_map_eq_of_injective (Int.castRingHom ℚ).injective_int p
  have e : (shifted p).natDegree = p.natDegree := by
    rw [shifted,natDegree_comp,natDegree_X_sub_C,d,mul_one]
  have hn : rational p ≠ 0 := (hp.map (algebraMap ℤ ℚ)).ne_zero
  have hm : shifted p ≠ 0 := by
    intro hz
    rw [hz,natDegree_zero] at e
    omega
  apply sub_eq_zero.mp
  apply eq_zero_of_dvd_of_natDegree_lt ((separate p hp).mul_dvd h k)
  rw [natDegree_mul hn hm,d,e]
  exact lt_of_le_of_lt (natDegree_sub_le f g) (by omega)

-- Numerical last step of the finite-field obstruction, with Q = 1 + k*m.
theorem obstruction (e m k : ℕ) (he : 1 ≤ e) (hm : 1 < m) (hk : 1 ≤ k) :
    (e*(1+k*m) < 2*(e*m)-1 ↔ k = 1 ∧ e*m > 2) ∧
    (e*(1+k*m) < 2*(e*m+1)-1 ↔ k = 1) := by
  by_cases h : k = 1
  · subst k
    have hprod := Nat.mul_le_mul_left e hm
    have h2 := Nat.mul_le_mul_left e (show 2 ≤ m by omega)
    simp only [one_mul, mul_add, mul_one, true_and, iff_true]
    constructor
    · constructor <;> intro <;> omega
    · omega
  · have h2 := Nat.mul_le_mul_left (e*m) (show 2 ≤ k by omega)
    rw [mul_add,mul_one,← mul_assoc, mul_right_comm e k m]
    omega

-- All polynomial expressions in x over the prime subring are fixed by Frobenius².
theorem fixed {R : Type} [CommRing R] [CharP R 3] (x : R) (hx : x^8 = 1)
    (p : ℤ[X]) : (aeval x p)^9 = aeval x p := by
  have h9 : x^9 = x := by rw [pow_succ,hx,one_mul]
  have : Fact (Nat.Prime 3) := ⟨by decide⟩
  have add (a b : R) : (a+b)^9 = a^9+b^9 := add_pow_char_pow a b 3 2
  have ints (n : ℤ) : (n:R)^9 = (n:R) := by
    induction n using Int.induction_on with
    | zero => simp
    | succ n ih => rw [Int.cast_add,Int.cast_one,add,ih,one_pow]
    | pred n ih => rw [sub_eq_add_neg,Int.cast_add,add,ih]
                   norm_num
  induction p using Polynomial.induction_on' with
  | add p q hp hq => rw [map_add,add,hp,hq]
  | monomial n a =>
    rw [← C_mul_X_pow_eq_monomial,map_mul,map_pow,aeval_C,aeval_X,mul_pow,pow_right_comm x n 9,h9]
    simp [ints]

-- No family of evaluations, even infinite, distinguishes X from X^9.
-- Both are products of two polynomials of degree below eight (X^4 * X^5 vs 1 * X).
theorem collision {R I : Type} [CommRing R] [CharP R 3] (x : R) (hx : x^8 = 1)
    (points : I → ℤ[X]) :
    ¬ Function.Injective (fun f : {p : ℤ[X] // p.natDegree ≤ 14} =>
      fun i => aeval (aeval x (points i)) f.val) := by
  intro inj
  let a : {p : ℤ[X] // p.natDegree ≤ 14} := ⟨X^9, by simp⟩
  let b : {p : ℤ[X] // p.natDegree ≤ 14} := ⟨X, by simp⟩
  have eq : a = b := by
    apply inj
    funext i
    simpa only [a,b,map_pow,aeval_X] using fixed x hx (points i)
  have d := congrArg (fun p => p.val.natDegree) eq
  simp [a,b] at d

-- A linear decoder after clearing a power-of-two denominator would still
-- separate the two ninth coefficients modulo 3, which is impossible.
theorem noDecoder {R I : Type} [CommRing R] [CharP R 3] (x : R) (hx : x^8 = 1)
    (points : I → ℤ[X]) (m : ℕ) (decode : (I → R) → ZMod 3)
    (correct : ∀ p : ℤ[X], p.natDegree ≤ 14 →
      decode (fun i => aeval (aeval x (points i)) p) = 2^m * (p.coeff 9 : ZMod 3)) :
    False := by
  have h : (fun i => aeval (aeval x (points i)) ((X : ℤ[X])^9)) =
      (fun i => aeval (aeval x (points i)) (X : ℤ[X])) := by
    funext i
    rw [map_pow, aeval_X, fixed x hx]
  have d := congrArg decode h
  rw [correct _ (by simp), correct _ (by simp)] at d
  have hn : (2 : ZMod 3)^m ≠ 0 := pow_ne_zero _ (by decide)
  simp [coeff_X, hn] at d

end Archive.Observations
