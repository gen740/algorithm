module
public import Mathlib.LinearAlgebra.Vandermonde
public import Proofs.Triangle
public import Proofs.Substitution
public section

namespace Archive.Triangle
open Matrix Substitution

variable {K : Type} [Field K] (w : ℕ → ℕ → K) {n : ℕ}

def Realizes {n : ℕ} (r : ℕ) : Prop :=
  ∃ a b c : Forms (Fin r) K, ∀ i j k, i ≤ n → j ≤ n → k ≤ n →
    coeff Finset.univ a b c i j k = if i+j = k then w i j else 0

theorem necessary (hw : ∀ i j, i+j < n+1 → w i j ≠ 0)
    (r : ℕ) (h : Realizes (n := n) w r) : 2*n+1 ≤ r := by
  obtain ⟨a,b,c,h⟩ := h
  have t : triangle Finset.univ a b c (fun _ _ => True) n := by
    intro i j k hi hj hk
    rw [h _ _ _ hi hj hk]
    split_ifs with he
    · exact iff_of_true (hw i j (by omega)) ⟨he,trivial⟩
    · simp [he]
  simpa using lower _ _ _ _ _ (by simp) _ t

theorem sufficient [CharZero K] (hw : ∀ i j, i+j < n+1 → w i j ≠ 0)
    (h : Balanced w (n+1)) : Realizes (n := n) w (2*n+1) := by
  obtain ⟨x,y,z,H⟩ := (criterion w hw).mp h
  let v : Fin (2*n+1) → K := fun t => (t.val : K)
  let V := vandermonde v
  have inj : Function.Injective v := by
    intro i j e
    apply Fin.ext
    exact Nat.cast_injective (R := K) e
  have inv : V⁻¹ * V = 1 :=
    nonsing_inv_mul V (isUnit_iff_ne_zero.mpr (det_vandermonde_ne_zero_iff.mpr inj))
  refine ⟨fun t i => x i*v t^i, fun t j => y j*v t^j,
          fun t k => if hk : k < 2*n+1 then z k * V⁻¹ ⟨k,hk⟩ t else 0, ?_⟩
  intro i j k hi hj hk
  let u : Fin (2*n+1) := ⟨k,by omega⟩
  let l : Fin (2*n+1) := ⟨i+j,by omega⟩
  have eq := congrArg (fun m => m u l) inv
  change (V⁻¹ * V) u l = (1 : Matrix _ _ K) u l at eq
  rw [Matrix.mul_apply, Matrix.one_apply] at eq
  calc
    _ = (x i*y j*z k) * ∑ t, V⁻¹ u t * V t l := by
      unfold coeff
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro t _
      dsimp only
      rw [dite_eq_left (show k < 2*n+1 by omega)]
      change x i*v t^i * (y j*v t^j) * (z k*V⁻¹ u t) =
         _ * (V⁻¹ u t * v t^(i+j))
      rw [pow_add]
      ring
    _ = _ := by
      rw [eq]
      have e : u = l ↔ i+j = k := by rw [Fin.ext_iff]; exact eq_comm
      by_cases hsum : i+j = k
      · rw [ite_eq_left (e.mpr hsum),ite_eq_left hsum,mul_one,H i j (by omega),hsum]
      · rw [ite_eq_right (mt e.mp hsum),ite_eq_right hsum,mul_zero]


theorem changeOne (v : ℕ → ℕ → K) (p q r : ℕ)
    (base : Realizes (n := n) v r)
    (same : ∀ i j, i ≠ p ∨ j ≠ q → w i j = v i j) :
    Realizes (n := n) w (r+1) := by
  obtain ⟨a,b,c,h⟩ := base
  refine ⟨Fin.cases (fun i => if i = p then 1 else 0) a,
          Fin.cases (fun j => if j = q then 1 else 0) b,
          Fin.cases (fun k => if p+q = k then w p q-v p q else 0) c,?_⟩
  intro i j k hi hj hk
  unfold coeff
  rw [Fin.sum_univ_succ]
  simp only [Fin.cases_zero, Fin.cases_succ]
  have e := h i j k hi hj hk
  unfold coeff at e
  rw [e]
  by_cases hp : i = p
  · subst i
    by_cases hq : j = q
    · subst j
      by_cases hk' : p+q = k <;> simp [hk']
    · simp [hq, same p j (.inr hq)]
  · simp [hp, same i j (.inl hp)]

theorem four [CharZero K] (hw : ∀ i j, i+j < 4 → w i j ≠ 0) :
    Realizes (n := 3) w 8 := by
  let d := w 1 2 * w 0 1 * w 2 0 / (w 1 0 * w 0 2)
  have h12 := hw 1 2 (by decide)
  have h01 := hw 0 1 (by decide)
  have h20 := hw 2 0 (by decide)
  have h10 := hw 1 0 (by decide)
  have h02 := hw 0 2 (by decide)
  have h11 := hw 1 1 (by decide)
  let v := fun i j => if i = 2 ∧ j = 1 then d else w i j
  have nz : ∀ i j, i+j < 4 → v i j ≠ 0 := by
    intro i j hij
    unfold v
    split
    · exact div_ne_zero (mul_ne_zero (mul_ne_zero h12 h01) h20) (mul_ne_zero h10 h02)
    · exact hw i j hij
  have good : Balanced v 4 := by
    intro i j hij
    by_cases hi : i = 0
    · subst i
      rw [Nat.zero_add]
    · obtain ⟨rfl,rfl⟩ : i = 1 ∧ j = 0 := by omega
      norm_num [ratio, v, d]
      field_simp
  apply changeOne (n := 3) w v 2 1 7 (sufficient (n := 3) v nz good)
  intro i j hij
  simp [v,show ¬(i = 2 ∧ j = 1) by omega]

end Archive.Triangle
