module
public import Proofs.Rank

@[expose] public section
namespace Archive.Jet
open Finset
variable {d : ℕ} {K T : Type} [Field K]

-- Every pair occurs once. "low" includes the value and all first derivatives.
abbrev Edge (d : ℕ) := {p : Fin d × Fin d // p.1 < p.2}
abbrev Slot (d : ℕ) := Option (Fin d) ⊕ Edge d
abbrev low (i : Option (Fin d)) : Slot d := .inl i
abbrev z : Slot d := low none
abbrev v (i : Fin d) : Slot d := low (some i)
abbrev m (e : Edge d) : Slot d := .inr e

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

def cross (u w x y : Slot d) : K := δ x u * δ y w + δ x w * δ y u

-- L,R specify which input mixed coefficients are independent. Missing
-- coordinates are padded with zeros (the target ignores them).
def spec (L R : Finset (Edge d)) (x y : Slot d) : Slot d → K
  | .inl none => δ x z * δ y z
  | .inl (some i) => cross z (v i) x y
  | .inr e => cross (v e.val.1) (v e.val.2) x y +
      (if e ∈ L then δ x (m e) * δ y z else 0) +
      (if e ∈ R then δ x z * δ y (m e) else 0)

abbrev Forms (d : ℕ) (T K : Type) := T → Slot d → K

def coef (s : Finset T) (a b c : Forms d T K) (x y k : Slot d) : K :=
  ∑ t ∈ s, a t x * b t y * c t k

def Plan (K : Type) [Field K] (L R : Finset (Edge d)) (r : ℕ) : Prop :=
  ∃ (T : Type) (_ : Fintype T) (a b c : Forms d T K),
    Fintype.card T = r ∧ ∀ x y k, coef univ a b c x y k = spec L R x y k

end Archive.Jet
