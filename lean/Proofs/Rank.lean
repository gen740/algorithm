module
public import Mathlib.LinearAlgebra.Matrix.Rank
public import Mathlib.Tactic.FinCases
public import Mathlib.Tactic.Ring

@[expose] public section
namespace Archive
open Matrix
variable {K I J O T : Type} [Field K] [Fintype O] [Fintype T]

-- A factorization with T scalar products must carry every independent output.
theorem lower [DecidableEq O] (a : T → I → K) (b : T → J → K) (c : O → T → K)
    (x : O → I) (y : O → J)
    (h : ∀ k l, ∑ t, c k t * (a t (x l) * b t (y l)) = if k = l then 1 else 0) :
    Fintype.card O ≤ Fintype.card T := by
  let A : Matrix O T K := Matrix.of c
  let B : Matrix T O K := Matrix.of fun t l => a t (x l)*b t (y l)
  have eq : A*B = 1 := by
    ext k l
    simpa only [A,B,Matrix.mul_apply,Matrix.of_apply,Matrix.one_apply] using h k l
  have bound := (Matrix.rank_mul_le_left A B).trans (Matrix.rank_le_card_width A)
  rwa [eq, Matrix.rank_one] at bound

theorem sevenLower (a b : T → ℕ → K) (c : Fin 7 → T → K)
    (h : ∀ i j : ℕ, i < 4 → j < 4 → ∀ k : Fin 7,
      ∑ t, c k t * (a t i * b t j) = if k.val = i+j then 1 else 0) :
    7 ≤ Fintype.card T := by
  rw [← Fintype.card_fin 7]
  apply lower a b c (fun k => min 3 k.val) (fun k => k.val-3)
  intro k l
  rw [h _ _ (by omega) (by omega)]
  split_ifs <;> first | rfl | omega

-- The same independent positions after exchanging the signal and output axes.
theorem filterLower (a b : T → ℕ → K) (c : Fin 7 → T → K)
    (h : ∀ i s : ℕ, i < 4 → s < 4 → ∀ j : Fin 7,
      ∑ t, b t s * (a t i * c j t) = if j.val = i+s then 1 else 0) :
    7 ≤ Fintype.card T := by
  apply sevenLower a b c
  intro i s hi hs j
  rw [← h i s hi hs j]
  apply Finset.sum_congr rfl
  intros
  ring

-- A four-product factorization of the affine mixed derivative cannot exist.
def aff (i j : Fin 3) (k : Fin 4) : K :=
  if (i.val = 0 ∨ j.val = 0 ∨ i ≠ j) ∧ i.val+j.val = k.val then 1 else 0

theorem affineImpossible (a b : Fin 4 → Fin 3 → K) (c : Fin 4 → Fin 4 → K)
    (h : ∀ i j k, ∑ t, c k t * (a t i * b t j) = aff i j k) : False := by
  let x : Fin 4 → Fin 3 := ![0,0,0,1]
  let y : Fin 4 → Fin 3 := ![0,1,2,2]
  let A : Matrix (Fin 4) (Fin 4) K := Matrix.of c
  let B : Matrix (Fin 4) (Fin 4) K := Matrix.of fun t l => a t (x l) * b t (y l)
  have eq : A * B = 1 := by
    ext k l
    simp only [A,B,Matrix.mul_apply,Matrix.of_apply,Matrix.one_apply,h]
    fin_cases l <;> fin_cases k <;> rfl
  have inv : B * A = 1 := mul_eq_one_comm.mp eq
  have inSpan (t : Fin 4) (i j : Fin 3) :
      a t i * b t j = ∑ k, B t k * aff i j k := by
    let v : Matrix (Fin 4) Unit K := Matrix.of (fun l _ => a l i * b l j)
    have e : B * (A * v) = v := by rw [← Matrix.mul_assoc, inv, Matrix.one_mul]
    have g := congrArg (fun m => m t ()) e
    simpa only [A, v, Matrix.mul_apply, Matrix.of_apply, h] using g.symm
  have zero (t : Fin 4) : a t 1 * b t 2 = 0 := by
    have h1 := inSpan t 1 1
    have h2 := inSpan t 2 2
    have h3 := inSpan t 1 2
    have h4 := inSpan t 2 1
    simp [aff,Fin.sum_univ_succ] at h1 h2 h3 h4
    rw [h3]
    rcases h1 with ha|hb <;> rcases h2 with hc|hd <;> simp_all
  have last := h 1 2 3
  simp [zero, aff] at last

end Archive
