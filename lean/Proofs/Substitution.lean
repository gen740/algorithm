module
public import Mathlib.LinearAlgebra.Matrix.Rank
public import Mathlib.Tactic.Ring

@[expose] public section
namespace Archive.Substitution
open Finset
variable {K T : Type} [Field K] [DecidableEq T]
abbrev Forms (T K : Type) := T → ℕ → K

def coeff (s : Finset T) (a b c : Forms T K) (i j k : ℕ) :=
  ∑ t ∈ s, a t i * b t j * c t k

def cancel (a : Forms T K) (p : T) (n : ℕ) : Forms T K :=
  fun t i => a t i - a p i / a p n * a t n

variable (s : Finset T) (a b c : Forms T K)

omit [DecidableEq T] in
lemma swap (i j k : ℕ) : coeff s a b c i j k = coeff s b a c j i k := by
  unfold coeff
  apply sum_congr rfl
  intros
  ring

omit [DecidableEq T] in
lemma pivot (i j k : ℕ) (h : coeff s a b c i j k ≠ 0) :
    ∃ t ∈ s, a t i ≠ 0 := by
  by_contra! bad
  apply h
  exact sum_eq_zero fun t ht => by rw [bad t ht,zero_mul,zero_mul]

lemma eliminate (p : T) (n : ℕ) (hp : p ∈ s) (hn : a p n ≠ 0) (i j k : ℕ) :
    coeff (s.erase p) (cancel a p n) b c i j k =
    coeff s a b c i j k - a p i/a p n * coeff s a b c n j k := by
  unfold coeff
  let f := fun t => cancel a p n t i * b t j * c t k
  have hz : f p = 0 := by simp [f,cancel,hn]
  have sum := add_sum_erase s f hp
  rw [hz,zero_add] at sum
  rw [sum,Finset.mul_sum,← sum_sub_distrib]
  apply sum_congr rfl
  intro t _
  dsimp [f,cancel]
  ring

-- n is the highest index, so the length is n+1.
def triangle (keep : ℕ → ℕ → Prop) (n : ℕ) : Prop :=
  ∀ i j k, i ≤ n → j ≤ n → k ≤ n → (coeff s a b c i j k ≠ 0 ↔ i+j = k ∧ keep i j)

theorem lower (mask : ℕ → ℕ → Prop)
    (edge : ∀ i, mask i 0 ∧ mask 0 i) (n : ℕ) (h : triangle s a b c mask n) : 2*n+1 ≤ s.card := by
  induction n generalizing s a b with
  | zero =>
    obtain ⟨p,hp,_⟩ := pivot s a b c 0 0 0 ((h 0 0 0 le_rfl le_rfl le_rfl).mpr ⟨rfl,(edge 0).1⟩)
    simpa using card_pos.mpr (show s.Nonempty from ⟨p,hp⟩)
  | succ n ih =>
    obtain ⟨p,hp,hn⟩ := pivot s a b c (n+1) 0 (n+1)
      ((h _ _ _ le_rfl (by omega) le_rfl).mpr ⟨rfl,(edge _).1⟩)
    let a' := cancel a p (n+1)
    have left := eliminate s a b c p (n+1) hp hn
    have keep (i j k : ℕ) (hj : j ≤ n+1) (hk : k ≤ n+1) (hz : n+1+j ≠ k) :
        coeff (s.erase p) b a' c j i k = coeff s a b c i j k := by
      have z : coeff s a b c (n+1) j k = 0 := by
        by_contra hne
        exact hz ((h _ _ _ le_rfl hj hk).mp hne).1
      rw [swap, left, z, mul_zero,sub_zero]
    have hq0 : coeff (s.erase p) b a' c (n+1) 0 (n+1) ≠ 0 := by
      rw [keep _ _ _ le_rfl le_rfl (by omega)]
      exact (h _ _ _ (by omega) le_rfl le_rfl).mpr ⟨by omega,(edge _).2⟩
    obtain ⟨q,hq,hb⟩ := pivot _ _ _ _ _ _ _ hq0
    have right := eliminate (s.erase p) b a' c q (n+1) hq hb
    have small : triangle ((s.erase p).erase q) a' (cancel b q (n+1)) c mask n := by
      intro i j k hi hj hk
      rw [swap, right, keep _ _ _ (by omega) (by omega) (by omega),
        keep _ _ _ (by omega) (by omega) (by omega)]
      have z : coeff s a b c i (n+1) k = 0 := by
        by_contra hnz
        have := (h _ _ _ (by omega) le_rfl (by omega)).mp hnz
        omega
      rw [z,mul_zero,sub_zero]
      exact h i j k (by omega) (by omega) (by omega)
    have hh := ih _ _ _ small
    rw [card_erase_of_mem hq, card_erase_of_mem hp] at hh
    omega


-- Binary indices encode monomials in commuting square-zero variables.
-- Outputs with overlapping bits are absent. Both input edges still survive.
theorem squareZero (n : ℕ)
    (h : ∀ i j k, i ≤ n → j ≤ n → k ≤ n →
      coeff s a b c i j k = if i+j = k ∧ (i &&& j) = 0 then 1 else 0) :
    2*n+1 ≤ s.card := by
  apply lower s a b c (fun i j => i &&& j = 0) (by simp)
  intro i j k hi hj hk
  rw [h _ _ _ hi hj hk]
  split_ifs <;> simp_all

end Archive.Substitution
