module
public import Proofs.Rank
public import Mathlib.FieldTheory.Finite.Basic

@[expose] public section
namespace Archive.SmallFields
open Matrix
variable {K : Type} [Field K]

-- Coefficient of the product of two basis elements 1, x, y, xy in the
-- output order (1,D,D²,x,Dx,y,Dy,xy), with x² = y² = D.
def slot : Fin 4 → Fin 4 → Fin 8 :=
  ![![0,3,5,7], ![3,1,7,6], ![5,7,1,4], ![7,6,4,2]]

def Computes (a b : Fin 8 → Fin 4 → K) (c : Fin 8 → Fin 8 → K) : Prop :=
  ∀ i j k, ∑ t, c k t * (a t i * b t j) = if k = slot i j then 1 else 0

-- The eight output slices are independent. With eight products there is
-- no room for a product outside their span.
theorem equalSlots (a b : Fin 8 → Fin 4 → K) (c : Fin 8 → Fin 8 → K)
    (h : Computes a b c) (t : Fin 8) (i j u v : Fin 4) (e : slot i j = slot u v) :
    a t i * b t j = a t u * b t v := by
  unfold Computes at h
  let x : Fin 8 → Fin 4 := ![0,1,3,0,2,0,1,0]
  let y : Fin 8 → Fin 4 := ![0,1,3,1,3,2,3,3]
  let A : Matrix (Fin 8) (Fin 8) K := Matrix.of c
  let B : Matrix (Fin 8) (Fin 8) K := Matrix.of fun r l => a r (x l) * b r (y l)
  have eq : A * B = 1 := by
    ext k l
    have key : slot (x l) (y l) = l := by fin_cases l <;> rfl
    simp only [A,B,Matrix.mul_apply,Matrix.of_apply,Matrix.one_apply,h,key]
  have inv : B * A = 1 := mul_eq_one_comm.mp eq
  let col : Fin 4 → Fin 4 → Matrix (Fin 8) Unit K :=
    fun r s => Matrix.of (fun l _ => a l r * b l s)
  have same : A * col i j = A * col u v := by
    ext k l
    simp only [A,col,Matrix.mul_apply,Matrix.of_apply,h,e]
  have p := congrArg (B * ·) same
  rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, inv, Matrix.one_mul, Matrix.one_mul] at p
  exact congrArg (fun m => m t ()) p

-- A rank-one slice cannot distinguish x from Dx over these two fields.
theorem collapse (sq : ∀ z : K, z ≠ 0 → z^2 = 1)
    (m : Fin 4 → Fin 4 → K)
    (minor : ∀ i j u v, m i j * m u v = m i v * m u j)
    (same : ∀ i j u v, slot i j = slot u v → m i j = m u v) :
    m 0 1 = m 2 3 := by
  have a : m 0 1 ^ 2 = m 0 0 * m 1 1 := by
    rw [minor 0 0 1 1, same 1 0 0 1 rfl, pow_two]
  have b : m 0 3 ^ 2 = m 0 0 * m 3 3 := by
    rw [minor 0 0 3 3, same 3 0 0 3 rfl, pow_two]
  have d : m 1 1 ^ 2 = m 0 3 ^ 2 := by
    calc
      _ = m 1 1 * m 2 2 := by rw [same 2 2 1 1 rfl, pow_two]
      _ = _ := by rw [minor, same 1 2 0 3 rfl, same 2 1 0 3 rfl, pow_two]
  have f : m 2 3 ^ 2 = m 1 1 * m 3 3 := by
    rw [← same 2 2 1 1 rfl, minor 2 2 3 3, same 3 2 2 3 rfl, pow_two]
  by_cases h : m 0 1 = 0
  · rw [h,zero_pow (by decide)] at a
    have z : m 1 1 = 0 := by
      rcases mul_eq_zero.mp a.symm with l|r
      · rw [l,zero_mul] at b
        by_contra nz; exact pow_ne_zero 2 nz (d.trans b)
      · exact r
    rw [z,zero_mul] at f
    apply h.trans; symm; by_contra nz; exact pow_ne_zero 2 nz f
  have nz := mul_ne_zero_iff.mp (show m 0 0 * m 1 1 ≠ 0 by rw [← a]; exact pow_ne_zero _ h)
  have id : m 0 0 = m 1 1 := by
    apply mul_left_cancel₀ nz.1
    rw [← pow_two, sq _ nz.1, ← a, sq _ h]
  apply mul_left_cancel₀ nz.1
  calc
    _ = m 0 1 * m 2 2 := by rw [same 2 2 1 1 rfl, id, mul_comm]
    _ = m 0 2 * m 2 1 := minor _ _ _ _
    _ = m 0 2 * m 3 0 := by rw [same 2 1 3 0 rfl]
    _ = m 0 0 * m 2 3 := by rw [minor, same 3 2 2 3 rfl]

theorem impossible (sq : ∀ z : K, z ≠ 0 → z^2 = 1)
    (a b : Fin 8 → Fin 4 → K) (c : Fin 8 → Fin 8 → K) : ¬ Computes a b c := by
  intro h
  have eq (t) : a t 0 * b t 1 = a t 2 * b t 3 :=
    collapse sq (fun i j => a t i * b t j) (by intros; ring) (equalSlots a b c h t)
  have hu := h 0 1 3
  have hv := h 2 3 3
  simp only [eq, show slot 0 1 = 3 from rfl, ite_true] at hu
  rw [ite_eq_right (by decide)] at hv
  exact one_ne_zero (hu.symm.trans hv)

theorem two (a b : Fin 8 → Fin 4 → ZMod 2) (c : Fin 8 → Fin 8 → ZMod 2) :
    ¬ Computes a b c := impossible (by decide) a b c

theorem three (a b : Fin 8 → Fin 4 → ZMod 3) (c : Fin 8 → Fin 8 → ZMod 3) :
    ¬ Computes a b c := impossible (by decide) a b c

-- Clear denominators of any proposed eight-product formula. A common
-- integer output multiplier d must vanish in both residue fields.
theorem reduceScale (p : ℕ) [Fact p.Prime] (small : ∀ z : ZMod p, z ≠ 0 → z^2 = 1)
    (a b : Fin 8 → Fin 4 → ℤ) (c : Fin 8 → Fin 8 → ℤ) (d : ℤ)
    (h : ∀ i j k, ∑ t, c k t * (a t i * b t j) = if k = slot i j then d else 0) :
    (d : ZMod p) = 0 := by
  by_contra nz
  apply impossible small (fun t i => (a t i : ZMod p)) (fun t i => (b t i : ZMod p))
    (fun k t => (d : ZMod p)⁻¹ * (c k t : ZMod p))
  intro i j k
  simp only [mul_assoc, ← Finset.mul_sum]
  have e := congrArg (fun x : ℤ => (x : ZMod p)) (h i j k)
  simp only [Int.cast_sum, Int.cast_mul] at e
  rw [e]
  split <;> simp_all only [Int.cast_zero, inv_mul_cancel₀ nz, mul_zero]

theorem sixDivides (a b : Fin 8 → Fin 4 → ℤ) (c : Fin 8 → Fin 8 → ℤ) (d : ℤ)
    (h : ∀ i j k, ∑ t, c k t * (a t i * b t j) = if k = slot i j then d else 0) :
    6 ∣ d := by
  have h2 := (ZMod.intCast_zmod_eq_zero_iff_dvd d 2).mp (reduceScale 2 (by decide) a b c d h)
  have h3 := (ZMod.intCast_zmod_eq_zero_iff_dvd d 3).mp (reduceScale 3 (by decide) a b c d h)
  omega

-- Common output multiplier after clearing all denominators.
def Scaled (d : ℤ) : Prop :=
  ∃ (a b : Fin 8 → Fin 4 → ℤ) (c : Fin 8 → Fin 8 → ℤ),
    ∀ i j k, ∑ t, c k t * (a t i * b t j) = if k = slot i j then d else 0

def evalRows : Fin 8 → Fin 4 → ℤ :=
  ![![1,0,0,0], ![0,0,0,1], ![1,1,1,1], ![1,-1,-1,1],
    ![1,2,2,4], ![1,1,-1,-1], ![1,-1,1,-1], ![1,2,-2,-4]]

def restore : Fin 8 → Fin 8 → ℤ :=
  ![![12,0,0,0,0,0,0,0], ![-12,-12,3,3,0,3,3,0], ![0,12,0,0,0,0,0,0],
    ![-6,24,6,-2,-1,6,-2,-1], ![6,-24,-3,-1,1,-3,-1,1],
    ![0,0,6,-2,-1,-6,2,1], ![0,0,-3,-1,1,3,1,-1], ![0,0,3,3,0,-3,-3,0]]

set_option maxHeartbeats 2200000 in
theorem twelve : Scaled 12 := by
  refine ⟨evalRows, evalRows, restore, ?_⟩
  simp only [Fin.sum_univ_succ, Finset.univ_eq_empty, Finset.sum_empty]
  decide +kernel

-- A denominator from the powers of s works exactly when both 2 and 3 are allowed.
theorem denominators (s : ℕ) (_hs : 0 < s) : (∃ m : ℕ, Scaled ((s : ℤ)^m)) ↔ 6 ∣ s := by
  constructor
  · rintro ⟨m, a, b, c, h⟩
    have t : 6 ∣ s^m := by exact_mod_cast sixDivides a b c _ h
    have e := Nat.Prime.dvd_of_dvd_pow (by decide : Nat.Prime 2)
      (dvd_trans (by decide : 2 ∣ 6) t)
    have f := Nat.Prime.dvd_of_dvd_pow (by decide : Nat.Prime 3)
      (dvd_trans (by decide : 3 ∣ 6) t)
    omega
  · rintro ⟨u, rfl⟩
    obtain ⟨a,b,c,h⟩ := twelve
    refine ⟨2,a,b,fun k t => (3 * (u : ℤ)^2) * c k t, ?_⟩
    intro i j k
    simp only [mul_assoc, ← Finset.mul_sum, h, Nat.cast_mul, Nat.cast_ofNat]
    split <;> ring

end Archive.SmallFields
