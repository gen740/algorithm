module
public import Proofs.Puncture
public import Mathlib.Tactic.FinCases
public import Mathlib.Tactic.FieldSimp
@[expose] public section
namespace Archive.Dense
open Matrix Finset Archive.Puncture
open scoped Classical
noncomputable section

variable {I J T K : Type} [Field K]
abbrev Vec (K : Type) := Fin 3 → K

def skew (x : Vec K) (i j : Fin 3) : K :=
  ![![0, x 2, -x 1], ![-x 2, 0, x 0], ![x 1, -x 0, 0]] i j

def u (x : Vec K) : Vec K :=
  if x 2 = 0 then ![-x 1,x 0,0] else ![x 2,0,-x 0]

def v (x : Vec K) : Vec K :=
  if x 2 = 0 then ![0,0,1] else ![0,1,-x 1/x 2]

lemma wedge (x : Vec K) (i j : Fin 3) :
    skew x i j = u x i * v x j - v x i * u x j := by
  by_cases h : x 2 = 0 <;> fin_cases i <;> fin_cases j <;>
    simp [skew,u,v,h] <;> (try field_simp)
  ring

-- The two matrices have 2 columns/rows per product, including zero projections.
def left (x : T → Vec K) (a : T → I → K) :
    Matrix (I × Fin 3) (T × Bool) K :=
  Matrix.of fun i t => a t.1 i.1 * (if t.2 then u (x t.1) i.2 else v (x t.1) i.2)

def right (x : T → Vec K) (b : T → J → K) :
    Matrix (T × Bool) (J × Fin 3) K :=
  Matrix.of fun t j => b t.1 j.1 * (if t.2 then v (x t.1) j.2 else -u (x t.1) j.2)

def flat (f : I → J → Vec K) : Matrix (I × Fin 3) (J × Fin 3) K :=
  Matrix.of fun i j => skew (f i.1 j.1) i.2 j.2

def represents [Fintype T] (f : I → J → Vec K) (x : T → Vec K)
    (a : T → I → K) (b : T → J → K) : Prop :=
  ∀ i j k, f i j k = ∑ t, x t k * a t i * b t j

lemma factor [Fintype T] {f : I → J → Vec K} {x : T → Vec K}
    {a : T → I → K} {b : T → J → K} (h : represents f x a b) :
    flat f = left x a * right x b := by
  ext ⟨i,p⟩ ⟨j,q⟩
  have g : skew (f i j) p q = ∑ t, skew (x t) p q * a t i * b t j := by
    fin_cases p <;> fin_cases q <;> simp [skew,h i j,← sum_neg_distrib]
  simp only [flat,left,right,of_apply,mul_apply,Fintype.sum_prod_type,Fintype.sum_bool,g]
  apply sum_congr rfl
  intro t _
  rw [wedge]
  simp
  ring

theorem rankBound [Fintype I] [Fintype J] [Fintype T] {f : I → J → Vec K}
    {x : T → Vec K} {a : T → I → K} {b : T → J → K} (h : represents f x a b) :
    (flat f).rank ≤ Fintype.card T * 2 := by
  rw [factor h]
  simpa using (rank_mul_le_left (left x a) (right x b)).trans (rank_le_card_width _)

theorem full [Fintype I] [Fintype J] [Fintype T] [DecidableEq T] {f : I → J → Vec K}
    {x : T → Vec K} {a : T → I → K} {b : T → J → K} (h : represents f x a b)
    (P : Matrix (T × Bool) (I × Fin 3) K) (Q : Matrix (J × Fin 3) (T × Bool) K)
    (hp : P * left x a = 1) (hq : right x b * Q = 1) :
    (flat f).rank = Fintype.card T * 2 := by
  apply le_antisymm (rankBound h)
  have eq : P * flat f * Q = 1 := by rw [factor h,← Matrix.mul_assoc,hp,Matrix.one_mul,hq]
  have g := (rank_mul_le_left (P * flat f) Q).trans (rank_mul_le_right P (flat f))
  simpa [eq,rank_one] using g

-- The three index maps need not have the same image. No assumption on zero.
theorem upper {d : ℕ} {A B C : Type} (i : A → Cube d) (j : B → Cube d) (k : C → Cube d) :
    ∃ (a : Cube d → A → ℚ) (b : Cube d → B → ℚ) (c : Cube d → C → ℚ),
      ∀ r s t, ∑ p, c p t * (a p r * b p s) =
        if join (i r) (j s) = k t then 1 else 0 := by
  refine ⟨fun p r => chi p (i r),fun p s => chi p (j s),
    fun p t => (2^d : ℚ)⁻¹ * chi p (k t),?_⟩
  intro r s t
  simp only [mul_assoc,← mul_sum,walsh]
  split <;> simp

-- Any plan for the original tensor induces a plan after the 3-slice projection.
def project {A : Type} [Fintype A] (p : A → Vec K) (f : A → I → J → K) :
    I → J → Vec K := fun i j k => ∑ r, p r k * f r i j

theorem projectedLower {A : Type} [Fintype A] [Fintype I] [Fintype J] [Fintype T]
    (p : A → Vec K) (f : A → I → J → K)
    (x : T → A → K) (a : T → I → K) (b : T → J → K)
    (eq : ∀ r i j, f r i j = ∑ t, x t r * a t i * b t j)
    (n : ℕ) (h : 2*n ≤ (flat (project p f)).rank) :
    n ≤ Fintype.card T := by
  let y := fun t k => ∑ r, p r k * x t r
  have dec : represents (project p f) y a b := by
    intro i j k
    simp only [project,eq,mul_sum,y,sum_mul]
    rw [sum_comm]
    apply sum_congr rfl
    intro t _
    exact sum_congr rfl fun _ _ => by ring
  have := h.trans (rankBound dec)
  omega

-- Abstract counting step of the splitting argument. For a connected component,
-- s is the number of Fourier terms, r the number in the competing decomposition.
-- The component dimension inequality and the three frame estimates are hypotheses.
theorem connectedCount (N a b c s r i j k : ℕ) (pos : 0 < s)
    (holes : a+b+c < N)
    (d₁ : (N-a)*s ≤ N*i) (d₂ : (N-b)*s ≤ N*j) (d₃ : (N-c)*s ≤ N*k)
    (connected : i+j+k ≤ s+r+1) : s ≤ r := by
  by_contra! bad
  have small : i+j+k ≤ s+s := by omega
  have lt : N*(s+s) < (N-a)*s + (N-b)*s + (N-c)*s := by
    rw [← add_mul,← add_mul, mul_add,← add_mul]
    exact Nat.mul_lt_mul_of_pos_right (by omega) pos
  have le := Nat.mul_le_mul_left N small
  rw [mul_add N (i+j),mul_add N i] at le
  omega

end
end Archive.Dense
