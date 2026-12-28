module
public import Proofs.Substitution
public import Mathlib.FieldTheory.Finite.Basic
public import Mathlib.Tactic.FinCases
public import Mathlib.Tactic.LinearCombination
public import Mathlib.Tactic.Linarith

@[expose] public section
namespace Archive.Wrap
open Matrix Finset
abbrev I := Fin 3

-- Coefficients of x^(i+j) reduced modulo x^3 + 1.
def cell (i j k : I) : ℤ :=
  if (i.val+j.val)%3 = k.val then (if i.val+j.val < 3 then 1 else -1) else 0

def Plan (scale : ℤ) (n : ℕ) : Prop :=
  ∃ a b c : Fin n → I → ℤ, ∀ i j k, ∑ r, a r i * b r j * c r k = scale * cell i j k

theorem four : Plan 3 4 := by
  let a : Fin 4 → I → ℤ := ![![1,0,-1],![0,-1,-1],![1,-1,-2],![1,-1,1]]
  refine ⟨a,a,![![3,3,0],![0,3,3],![-1,-2,-1],![1,-1,1]],?_⟩
  decide +kernel

theorem five : Plan 1 5 := by
  let a : Fin 5 → I → ℤ := ![![1,0,-1],![0,-1,-1],![1,-1,-2],![1,-1,-1],![0,0,1]]
  refine ⟨a,a,![![1,1,0],![0,1,1],![-1,0,-1],![1,-1,1],![2,-2,2]],?_⟩
  decide +kernel

lemma scaleBy {d : ℤ} {n : ℕ} (p : Plan d n) (q : ℤ) : Plan (q*d) n := by
  obtain ⟨a,b,c,h⟩ := p
  refine ⟨a,b,fun r k => q*c r k,?_⟩
  intro i j k
  rw [mul_assoc,← h,mul_sum]
  apply sum_congr rfl
  intros; ring

lemma pad {d : ℤ} {m n : ℕ} (h : Plan d m) (le : m ≤ n) : Plan d n := by
  induction le with
  | refl => exact h
  | @step n _ ih =>
    obtain ⟨a,b,c,eq⟩ := ih
    let ext (w : Fin n → I → ℤ) : Fin (n+1) → I → ℤ :=
      Fin.lastCases (motive := fun _ => I → ℤ) 0 w
    refine ⟨ext a,ext b,ext c,?_⟩
    intro i j k
    rw [Fin.sum_univ_castSucc]
    simpa only [ext,Fin.lastCases_castSucc,Fin.lastCases_last,Pi.zero_apply,
      zero_mul,add_zero] using eq i j k

-- Over Q a rank-one linear combination of output slices must be
-- proportional to evaluation at -1.
lemma noThree (a b c : I → I → ℚ)
    (h : ∀ i j k, ∑ t, c t k * (a t i * b t j) = (cell i j k : ℚ)) : False := by
  let A : Matrix I I ℚ := Matrix.of fun k t => c t k
  let B : Matrix I I ℚ := Matrix.of fun t l => a t 0 * b t l
  have eq : A * B = 1 := by
    ext k l
    rw [mul_apply,one_apply]
    simp only [A,B,of_apply,h]
    fin_cases k <;> fin_cases l <;> decide
  have iv : B*A = 1 := mul_eq_one_comm.mp eq
  have hit (t i j : I) : a t i * b t j = ∑ k, B t k * (cell i j k : ℚ) := by
    let v : Matrix I Unit ℚ := Matrix.of fun l _ => a l i * b l j
    have e : B * (A * v) = v := by rw [← Matrix.mul_assoc,iv,Matrix.one_mul]
    have g := congrArg (fun m => m t ()) e
    simpa only [A,v,Matrix.mul_apply,of_apply,h] using g.symm
  have same (t : I) : B t 0 = B t 2 := by
    have m (i j k l : I) :
        (a t i*b t j)*(a t k*b t l) = (a t i*b t l)*(a t k*b t j) := by ring
    have x := m 0 0 1 2
    have y := m 0 1 1 2
    have z := m 0 1 1 0
    simp [hit,cell,Fin.sum_univ_succ] at x y z
    by_contra ne
    linarith [sq_pos_of_ne_zero (sub_ne_zero.mpr ne),sq_nonneg (B t 0 + 2*B t 1 + B t 2)]
  have e : (A*B) 0 0 = (A*B) 0 2 := by simp [mul_apply,same]
  rw [eq] at e
  exact (by decide : (1 : Matrix I I ℚ) 0 0 ≠ (1 : Matrix I I ℚ) 0 2) e

theorem atLeastFour {d : ℤ} {n : ℕ} (hd : d ≠ 0) (p : Plan d n) : 4 ≤ n := by
  by_contra hn
  obtain ⟨a,b,c,h⟩ := pad p (show n ≤ 3 by omega)
  apply noThree (fun t i => a t i) (fun t i => b t i) (fun t i => (c t i : ℚ) / d)
  intro i j k
  have ne : (d : ℚ) ≠ 0 := by exact_mod_cast hd
  simp only [div_mul_eq_mul_div]
  simp only [div_eq_mul_inv,← sum_mul]
  rw [← div_eq_mul_inv,div_eq_iff ne,mul_comm (cell _ _ _ : ℚ)]
  simp only [mul_comm (c _ _ : ℚ)]
  exact_mod_cast h i j k


abbrev F := ZMod 3
-- Columns for (1+x)^i as inputs and coefficients in y=x+1 as outputs.
def input (i : ℕ) : I → F := if i=0 then ![1,0,0] else
  if i=1 then ![1,1,0] else ![1,2,1]
def output (k : ℕ) : I → F := if k=0 then ![1,-1,1] else
  if k=1 then ![0,1,-2] else ![0,0,1]

def image (i j k : ℕ) : F :=
  ∑ u, ∑ v, ∑ w, input i u * input j v * output k w * (cell u v w : F)

lemma triangle : ∀ i j k : I, image i j k = if i.val+j.val=k.val then 1 else 0 := by
  decide +kernel

def mix {n : ℕ} (s : ℕ → I → F) (a : Fin n → I → ℤ) (t : Fin n) (i : ℕ) :=
  ∑ u, s i u * (a t u : F)

lemma transport {d : ℤ} {n : ℕ} {a b c : Fin n → I → ℤ}
    (h : ∀ i j k, ∑ r, a r i * b r j * c r k = d * cell i j k) (i j k : ℕ) :
    Archive.Substitution.coeff univ (mix input a) (mix input b) (mix output c) i j k =
      (d : F) * image i j k := by
  have aux (u v w : I) : ∑ r, (a r u : F) * (b r v : F) * (c r w : F) =
      (d : F) * (cell u v w : F) := by
    exact_mod_cast congrArg (fun x : ℤ => (x : F)) (h u v w)
  unfold Archive.Substitution.coeff mix image
  simp only [sum_mul]
  simp only [mul_assoc]
  simp only [sum_mul]
  simp only [mul_sum]
  rw [sum_comm]
  apply sum_congr rfl
  intro u _
  rw [sum_comm]
  apply sum_congr rfl
  intro v _
  rw [sum_comm]
  apply sum_congr rfl
  intro w _
  calc
    _ = (input i u * input j v * output k w) *
        ∑ r, (a r u : F) * (b r v : F) * (c r w : F) := by
      rw [mul_sum]
      apply sum_congr rfl
      intros; ring
    _ = _ := by rw [aux]; ring

theorem atLeastFive {d : ℤ} {n : ℕ} (hd : ¬3 ∣ d) (p : Plan d n) : 5 ≤ n := by
  have nz : (d : F) ≠ 0 := fun e => hd ((ZMod.intCast_zmod_eq_zero_iff_dvd d 3).mp e)
  obtain ⟨a,b,c,h⟩ := p
  have tri : Archive.Substitution.triangle univ (mix input a) (mix input b) (mix output c)
      (fun _ _ => True) 2 := by
    intro i j k hi hj hk
    have e := triangle ⟨i,by omega⟩ ⟨j,by omega⟩ ⟨k,by omega⟩
    rw [transport h,e]
    by_cases eq : i+j=k <;> simp [eq,nz]
  simpa using Archive.Substitution.lower _ _ _ _ _ (by simp) 2 tri

theorem minimum (d : ℤ) (hd : d ≠ 0) :
    IsLeast {n | Plan d n} (if 3 ∣ d then 4 else 5) := by
  split
  · rename_i h
    obtain ⟨q,rfl⟩ := h
    exact ⟨by rw [mul_comm]; exact scaleBy four q,fun _ h => atLeastFour hd h⟩
  · rename_i h
    exact ⟨by simpa using scaleBy five d,fun _ z => atLeastFive h z⟩

end Archive.Wrap
