module
public import Mathlib.LinearAlgebra.Matrix.Rank
public import Mathlib.Tactic.Ring
public section

-- Generated from state.json. Each digit is (left, right, output), high bit first.
namespace Archive.Recursive
set_option maxRecDepth 10000
set_option maxHeartbeats 4000000
abbrev Digit := Fin 8
def base : Fin 3 → Fin 3 → Fin 2 → ℤ := ![![![1,0],![0,1],![1,1]],![![0,1],![1,0],![-1,1]],![![-1,1],![1,1],![1,0]]]
def maps : Fin 2 → Fin 3 → Fin 2 → Fin 4 → ℤ := ![![![![1,0,0,-1],![0,1,1,0]],![![1,0,0,-1],![0,1,1,0]],![![-1,0,0,1],![0,-1,-1,0]]],![![![1,0,0,1],![0,1,-1,0]],![![1,0,0,1],![0,1,-1,0]],![![-1,0,0,-1],![0,-1,1,0]]]]

def bit (x : Digit) (k : Fin 3) : Fin 2 := Fin.ofNat 2 (x.val/2^(2-k.val))

def initial (x : Digit) := ∑ t, ∏ k, base t k (bit x k)
def transition (x y : Digit) (f : Digit → ℤ) :=
  ∑ t, ∑ u, (∏ k, maps t k (bit u k)
    (Fin.ofNat 4 (2*(bit x k).val + (bit y k).val))) * f u

def digit (x : Digit) : ℤ :=
  let i := (bit x 0).val
  let j := (bit x 1).val
  let k := (bit x 2).val
  if i ^^^ j = k then (-1:ℤ)^(1-k+i*j) else 0

theorem terminal : ∀ x, initial x = digit x := by decide +kernel
theorem step : ∀ x y, transition x y digit = 2*digit x*digit y := by decide +kernel

-- The newest trailing digit is stored first.
def run (tail : List Digit) (x : Digit) : ℤ :=
  match tail with
  | [] => initial x
  | y :: ys => transition x y (run ys)

theorem allLengths (xs : List Digit) (x : Digit) :
    run xs x = 2^xs.length * digit x * (xs.map digit).prod := by
  induction xs generalizing x with
  | nil => simp [run,terminal]
  | cons y ys ih =>
    have scale (d : ℤ) :
        transition x y (fun u => 2^ys.length * digit u * d) =
          2^ys.length * transition x y digit * d := by
      unfold transition
      rw [Finset.mul_sum,Finset.sum_mul]
      apply Finset.sum_congr rfl
      intro t _
      rw [Finset.mul_sum,Finset.sum_mul]
      apply Finset.sum_congr rfl
      intros
      ring
    rw [run,funext ih,scale,step,List.length_cons,List.map_cons,List.prod_cons,pow_succ]
    ring

def cost : ℕ → ℕ
  | 0 => 3
  | n+1 => 2*cost n

theorem products (extra : ℕ) : cost extra = 3*2^extra := by
  induction extra with
  | zero => decide
  | succ n ih => rw [cost,ih,pow_succ]; ring

end Archive.Recursive
