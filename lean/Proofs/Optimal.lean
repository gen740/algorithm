module
public import Proofs.Rank
public import Proofs.Substitution
public import Mathlib.Tactic.NormNum

public section
namespace Archive
open Substitution

def DualProgram (r : ℕ) : Prop :=
  ∃ a b c : Fin r → Fin 4 → ℚ, ∀ i j k : Fin 4,
    ∑ t, a t i * b t j * c t k =
      if i.val+j.val = k.val ∧ i.val &&& j.val = 0 then 1 else 0

def AffineProgram (r : ℕ) : Prop :=
  ∃ (a b : Fin r → Fin 3 → ℚ) (c : Fin 4 → Fin r → ℚ), ∀ i j k,
    ∑ t, c k t * (a t i * b t j) = aff i j k

def left : Fin 7 → Fin 4 → ℚ :=
  ![![1,0,0,0], ![0,1,1,0], ![1,1,1,0], ![0,1,-1,0], ![1,1,-1,0],
    ![1,0,0,0], ![0,0,0,1]]

def right : Fin 7 → Fin 4 → ℚ :=
  ![![1,0,0,0], ![0,1,1,0], ![1,1,1,0], ![0,1,-1,0], ![1,1,-1,0],
    ![0,0,0,1], ![1,0,0,0]]

def output : Fin 4 → Fin 7 → ℚ :=
  ![![1,0,0,0,0,0,0], ![-1,-1/2,1/2,-1/2,1/2,0,0],
    ![0,-1/2,1/2,1/2,-1/2,0,0], ![0,1/2,0,-1/2,0,1,1]]

set_option maxRecDepth 10000
set_option maxHeartbeats 3000000

theorem seven : IsLeast {r | DualProgram r} 7 := by
  constructor
  · refine ⟨left,right,fun t k => output k t,?_⟩
    decide +kernel
  · rintro r ⟨a,b,c,h⟩
    let lift := fun (x : Fin r → Fin 4 → ℚ) (t : Fin r) (i : ℕ) =>
      x t (Fin.ofNat 4 i)
    have h' := squareZero Finset.univ (lift a) (lift b) (lift c) 3
    rw [Finset.card_univ,Fintype.card_fin] at h'
    apply h'
    intro i j k hi hj hk
    have e := h (Fin.ofNat 4 i) (Fin.ofNat 4 j) (Fin.ofNat 4 k)
    simpa only [coeff,lift,Fin.val_ofNat, Nat.mod_eq_of_lt (show i < 4 by omega),
      Nat.mod_eq_of_lt (show j < 4 by omega), Nat.mod_eq_of_lt (show k < 4 by omega)] using e

theorem five : IsLeast {r | AffineProgram r} 5 := by
  constructor
  · refine ⟨fun t i => left (Fin.castLE (by decide) t) (Fin.castLE (by decide) i),
      fun t i => right (Fin.castLE (by decide) t) (Fin.castLE (by decide) i),
      fun k t => output k (Fin.castLE (by decide) t), ?_⟩
    decide +kernel
  · rintro r ⟨a,b,c,h⟩
    have lb : 4 ≤ r := by
      let x : Fin 4 → Fin 3 := ![0,0,0,1]
      let y : Fin 4 → Fin 3 := ![0,1,2,2]
      rw [← Fintype.card_fin 4, ← Fintype.card_fin r]
      apply Archive.lower a b c x y
      intro k l
      rw [h]
      fin_cases l <;> fin_cases k <;> rfl
    by_contra hn
    obtain rfl : r = 4 := by omega
    exact affineImpossible a b c h

end Archive
