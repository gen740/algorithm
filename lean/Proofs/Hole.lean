module
public import Mathlib.LinearAlgebra.Matrix.Rank

@[expose] public section
namespace Archive.Hole
open Matrix Finset
variable {K D T : Type} [Field K] [Fintype D] [DecidableEq D] [Fintype T]

-- A two-sided unit z, x*x=z, and x*y=0 obstruct length dim D.
-- Only the indicated slices are needed. No associativity hypothesis.
theorem gap (a b c : T → D → K) (z x y : D)
    (h0 : ∀ j k, ∑ t, c t k * (a t z * b t j) = if k = j then 1 else 0)
    (hy : ∀ k, ∑ t, c t k * (a t y * b t z) = if k = y then 1 else 0)
    (hxx : ∀ k, ∑ t, c t k * (a t x * b t x) = if k = z then 1 else 0)
    (hxy : ∀ k, ∑ t, c t k * (a t x * b t y) = 0) :
    Fintype.card D < Fintype.card T := by
  classical
  let A : Matrix D T K := Matrix.of fun k t => c t k
  let B : Matrix T D K := Matrix.of fun t j => a t z * b t j
  have h : A*B = 1 := by
    ext i j
    rw [mul_apply,one_apply]
    exact h0 j i
  have r := (rank_mul_le_left A B).trans (rank_le_card_width A)
  rw [h,rank_one] at r
  by_contra! le
  have inv : B*A = 1 := (mul_eq_one_comm_of_equiv (Fintype.equivOfCardEq (le_antisymm r le))).mp h
  have zero (v : T → K) (hv : ∀ k, ∑ t, c t k * v t = 0) (t : T) : v t = 0 := by
    have e : A *ᵥ v = 0 := funext hv
    have g := congrArg (fun w => B *ᵥ w) e
    simpa [mulVec_mulVec,inv] using congrFun g t
  have same (i j k : D) (eq : ∀ l, ∑ t, c t l * (a t i * b t j) = if l=k then 1 else 0)
      (t : T) : a t i * b t j = a t z * b t k := by
    apply sub_eq_zero.mp
    refine zero (fun q => a q i * b q j - a q z * b q k) ?_ t
    intro l
    simp only [mul_sub,sum_sub_distrib,eq,h0,sub_self]
  have vanish (t : T) : a t z * b t y = 0 := by
    have u : a t x * b t y = 0 := zero (fun q => a q x * b q y) hxy t
    by_contra nz
    obtain ⟨p,q⟩ := mul_ne_zero_iff.mp nz
    have w := (mul_eq_zero.mp u).resolve_right q
    have e := same x x z hxx t
    rw [w,zero_mul,eq_comm] at e
    have g := same y z y hy t
    exact nz (by rw [← g,(mul_eq_zero.mp e).resolve_left p,mul_zero])
  have bad := h0 y y
  simp [vanish] at bad

abbrev S := Fin 7
def xor (i j k : S) : ℚ := if i.val ^^^ j.val = k.val then 1 else 0
def Plan (n : ℕ) : Prop := ∃ a b c : Fin n → S → ℚ, ∀ i j k,
  ∑ t, c t k * (a t i * b t j) = xor i j k

theorem lower {n : ℕ} (p : Plan n) : 8 ≤ n := by
  obtain ⟨a,b,c,h⟩ := p
  have lt := gap a b c 0 1 6
    (by intro j k; rw [h]; exact (by decide : ∀ j k : S, xor 0 j k = if k=j then 1 else 0) j k)
    (by intro k; rw [h]; exact (by decide : ∀ k : S, xor 6 0 k = if k=6 then 1 else 0) k)
    (by intro k; rw [h]; exact (by decide : ∀ k : S, xor 1 1 k = if k=0 then 1 else 0) k)
    (by intro k; rw [h]; exact (by decide : ∀ k : S, xor 1 6 k = 0) k)
  simp [S] at lt
  omega

def sign (t : Fin 8) (i : S) : ℚ :=
  if ((t.val &&& i.val).testBit 0 ^^ (t.val &&& i.val).testBit 1 ^^
    (t.val &&& i.val).testBit 2) then -1 else 1

set_option maxHeartbeats 3000000 in
theorem minimum : IsLeast {n | Plan n} 8 := by
  refine ⟨⟨sign,sign,fun t k => sign t k / 8,?_⟩,fun _ h => lower h⟩
  decide +kernel

end Archive.Hole
