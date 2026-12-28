module
public import Proofs.Substitution
public import Proofs.TopRank

@[expose] public section
namespace Archive.FullLine
open Finset Archive.Substitution

-- Both inputs have ALL coefficients through k. Coefficients past k are ignored.
def Plan (K : Type) [Field K] (k r : ℕ) : Prop :=
  ∃ (T : Type) (_ : Fintype T) (a b c : Forms T K), Fintype.card T = r ∧
    ∀ i j u, i ≤ k → j ≤ k → u ≤ k →
      coeff univ a b c i j u = if i+j = u then 1 else 0

theorem bound {K : Type} [Field K] {k r : ℕ} (p : Plan K k r) : 2*k+1 ≤ r := by
  classical
  obtain ⟨T,inst,a,b,c,rfl,h⟩ := p
  rw [← card_univ]
  apply lower _ a b c (fun _ _ => True) (by simp)
  intro i j u hi hj hu
  simp [h i j u hi hj hu]

def idx (k i : ℕ) : Fin (k+1) := ⟨min i k, by omega⟩
def add (k : ℕ) (i j : Fin (k+1)) : Fin (2*k+1) := ⟨i.val+j.val, by omega⟩

theorem minimum (K : Type) [Field K] [CharZero K] (k : ℕ) :
    IsLeast {r | Plan K k r} (2*k+1) := by
  refine ⟨?_,fun _ hp => bound hp⟩
  let W : Fin (2*k+1) → K := fun i => ((2^i.val : ℕ) : K)
  let U : Fin (k+1) → K := fun i => ((2^i.val : ℕ) : K)
  have inj : Function.Injective W :=
    Nat.cast_injective.comp ((pow_right_strictMono₀ (by decide : (1 : ℕ) < 2)).injective.comp
      Fin.val_injective)
  have mul : ∀ i j, W (add k i j) = U i * U j := by
    intros; simp [U,W,add,pow_add]
  obtain ⟨c,h⟩ := Archive.TopRank.weights U U W inj mul
  let T := Fin (Fintype.card (Fin (2*k+1)))
  let a : Forms T K := fun t i => U (idx k i) ^ t.val
  refine ⟨T,inferInstance,a,a,fun t u => c t (idx (2*k) u),by simp [T],?_⟩
  intro i j u hi hj hu
  have e := h (idx k i) (idx k j) (idx (2*k) u)
  simpa only [coeff,a,Archive.TopPeel.δ,Fin.ext_iff,add,idx,min_eq_left hi,
    min_eq_left hj,min_eq_left (show u ≤ 2*k by omega)] using e

theorem cubic (K : Type) [Field K] [CharZero K] :
    IsLeast {r | Plan K 3 r} 7 ∧ ¬ Plan K 3 6 :=
  ⟨minimum K 3,fun h => (by decide : ¬ 2*3+1 ≤ 6) (bound h)⟩

end Archive.FullLine
