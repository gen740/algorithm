module
public import Proofs.SmallFields

public section
namespace Archive.Scale
open Archive.SmallFields

-- A rank-one integer slice respecting the eight slots has two even
-- differences with equal squares. Their sum therefore vanishes mod 4.
theorem four (m : Fin 4 → Fin 4 → ℤ)
    (minor : ∀ i j u v, m i j * m u v = m i v * m u j)
    (same : ∀ i j u v, slot i j = slot u v → m i j = m u v) :
    4 ∣ (m 0 1 - m 2 3) + (m 0 2 - m 1 3) := by
  have parity : 2 ∣ m 0 1 - m 2 3 := by
    have e := collapse (K := ZMod 2) (by decide) (fun i j => (m i j : ZMod 2))
      (fun i j u v => by simp only [← Int.cast_mul, minor i j u v])
      (fun i j u v h => by rw [same i j u v h])
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).mp
    rw [Int.cast_sub, e, sub_self]
  have left : m 0 1 ^ 2 = m 0 2 ^ 2 := by
    calc
      _ = m 0 0 * m 1 1 := by rw [minor 0 0 1 1, same 1 0 0 1 rfl, pow_two]
      _ = _ := by rw [same 1 1 2 2 rfl, minor 0 0 2 2, same 2 0 0 2 rfl, pow_two]
  have right : m 2 3 ^ 2 = m 1 3 ^ 2 := by
    calc
      _ = m 2 2 * m 3 3 := by rw [minor 2 2 3 3, same 3 2 2 3 rfl, pow_two]
      _ = _ := by rw [same 2 2 1 1 rfl, minor 1 1 3 3, same 3 1 1 3 rfl, pow_two]
  have cross : m 0 1 * m 2 3 = m 0 2 * m 1 3 := by
    rw [same 2 3 3 2 rfl, minor 0 1 3 2, same 3 1 1 3 rfl]
  have sq : (m 0 1 - m 2 3)^2 = (m 0 2 - m 1 3)^2 := by
    rw [sub_sq, sub_sq, left, right, mul_assoc, cross, mul_assoc]
  rcases sq_eq_sq_iff_eq_or_eq_neg.mp sq with h|h <;> omega

theorem necessity (d : ℤ) (hd : Scaled d) : 12 ∣ d := by
  by_cases z : d = 0
  · simp [z]
  obtain ⟨a,b,c,h⟩ := hd
  have six := sixDivides a b c d h
  have rational : Computes (fun t i => (a t i : ℚ)) (fun t i => (b t i : ℚ))
      (fun k t => (d : ℚ)⁻¹ * (c k t : ℚ)) := by
    intro i j k
    simp only [mul_assoc, ← Finset.mul_sum]
    have e := congrArg (fun v : ℤ => (v : ℚ)) (h i j k)
    simp only [Int.cast_sum, Int.cast_mul] at e
    rw [e]
    have nz : (d : ℚ) ≠ 0 := by exact_mod_cast z
    split <;> simp only [Int.cast_zero, inv_mul_cancel₀ nz, mul_zero]
  let m := fun t i j => a t i * b t j
  have per : ∀ t, 4 ∣ (m t 0 1 - m t 2 3) + (m t 0 2 - m t 1 3) := by
    intro t
    apply four
    · intros; unfold m; ring
    · intro i j u v e
      unfold m
      exact_mod_cast (equalSlots _ _ _ rational t i j u v e)
  have total : 4 ∣ ∑ t, c 3 t * ((m t 0 1 - m t 2 3) + (m t 0 2 - m t 1 3)) :=
    Finset.dvd_sum fun t _ => dvd_mul_of_dvd_right (per t) _
  simp only [m, mul_add, mul_sub, Finset.sum_add_distrib, Finset.sum_sub_distrib, h] at total
  simp only [ite_eq_left (show 3 = slot 0 1 from rfl), ite_eq_right (show 3 ≠ slot 2 3 by decide),
    ite_eq_right (show 3 ≠ slot 0 2 by decide), ite_eq_right (show 3 ≠ slot 1 3 by decide)] at total
  omega

theorem exactScale (d : ℤ) : Scaled d ↔ 12 ∣ d := by
  refine ⟨necessity d, ?_⟩
  rintro ⟨q,rfl⟩
  obtain ⟨a,b,c,h⟩ := twelve
  refine ⟨a,b,fun k t => q * c k t, ?_⟩
  intro i j k
  simp only [mul_assoc, ← Finset.mul_sum, h]
  split <;> ring

end Archive.Scale
