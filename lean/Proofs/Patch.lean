module
public import Proofs.SmallFields

public section
namespace Archive.Patch
open Archive.SmallFields Matrix

-- Flatten the input as (00,10,01,11). A full output uses index x+3y.
def pos (i j : Fin 4) : ℕ :=
  i.val % 2 + j.val % 2 + 3 * (i.val / 2 + j.val / 2)

def merge : ℕ → Fin 8
  | 0 => 0 | 1 => 3 | 2 => 1 | 3 => 5 | 4 => 7
  | 5 => 6 | 6 => 1 | 7 => 4 | _ => 2

theorem projection : ∀ i j, merge (pos i j) = slot i j := by decide +kernel

-- Integers with powers of s in the denominator. A common scale suffices.
def Plan (s r : ℕ) : Prop :=
  ∃ (m : ℕ) (a b : Fin r → Fin 4 → ℤ) (c : Fin 8 → Fin r → ℤ),
    ∀ i j k, ∑ t, c k t * (a t i * b t j) =
      if k = merge (pos i j) then (s : ℤ)^m else 0

theorem eight (s : ℕ) (hs : 0 < s) : Plan s 8 ↔ 6 ∣ s := by
  simpa only [Plan, projection, Scaled] using denominators s hs

def rows : Fin 9 → Fin 4 → ℤ :=
  ![![1,0,0,0],![0,1,0,0],![0,0,1,0],![0,0,0,1],
    ![1,1,0,0],![0,0,1,1],![1,0,1,0],![0,1,0,1],![1,1,1,1]]

def out : Fin 8 → Fin 9 → ℤ :=
  ![![1,0,0,0,0,0,0,0,0],![0,1,1,0,0,0,0,0,0],![0,0,0,1,0,0,0,0,0],
    ![-1,-1,0,0,1,0,0,0,0],![0,0,-1,-1,0,1,0,0,0],
    ![-1,0,-1,0,0,0,1,0,0],![0,-1,0,-1,0,0,0,1,0],
    ![1,1,1,1,-1,-1,-1,-1,1]]

set_option maxHeartbeats 3000000 in
theorem nine (s : ℕ) : Plan s 9 := by
  refine ⟨0,rows,rows,out,?_⟩
  simp only [pow_zero, Fin.sum_univ_succ, Finset.univ_eq_empty, Finset.sum_empty]
  decide +kernel

theorem bound (s r : ℕ) (hs : 0 < s) (hp : Plan s r) : 8 ≤ r := by
  obtain ⟨m,a,b,c,h⟩ := hp
  let x : Fin 8 → Fin 4 := ![0,1,3,0,2,0,1,0]
  let y : Fin 8 → Fin 4 := ![0,1,3,1,3,2,3,3]
  have reach : ∀ l, merge (pos (x l) (y l)) = l := by decide +kernel
  let d := (s : ℤ)^m
  have nz : (d : ℚ) ≠ 0 := by unfold d; positivity
  rw [← Fintype.card_fin 8, ← Fintype.card_fin r]
  apply Archive.lower (fun t i => (a t i : ℚ)) (fun t i => (b t i : ℚ))
    (fun k t => (d : ℚ)⁻¹ * (c k t : ℚ)) x y
  intro k l
  simp only [mul_assoc, ← Finset.mul_sum]
  have e := congrArg (fun v : ℤ => (v : ℚ)) (h (x l) (y l) k)
  simp only [Int.cast_sum, Int.cast_mul, reach] at e
  rw [e]
  split <;> simp only [← show d = (s : ℤ)^m from rfl, Int.cast_zero, inv_mul_cancel₀ nz, mul_zero]

theorem minimum (s : ℕ) (hs : 0 < s) :
    IsLeast {r | Plan s r} (if 6 ∣ s then 8 else 9) := by
  split
  next h => exact ⟨(eight s hs).mpr h, fun r hr => bound s r hs hr⟩
  next h =>
    refine ⟨nine s, ?_⟩
    intro r hr
    have lo := bound s r hs hr
    have ne : r ≠ 8 := by
      rintro rfl
      exact h ((eight s hs).mp hr)
    omega

end Archive.Patch
