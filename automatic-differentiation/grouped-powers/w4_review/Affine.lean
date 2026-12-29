import Std

namespace W4Review

variable {F : Type} [Lean.Grind.CommRing F]

/-- Sum over pairs (coefficient, affine parameter). -/
def moment (f : F → F) : List (F × F) → F
  | [] => 0
  | (a, t) :: rest => a * f t + moment f rest

theorem affine_product_moment (xs : List (F × F)) (x y u v : F) :
    moment (fun t => (x + t * u) * (y + t * v)) xs =
      moment (fun _ => 1) xs * (x * y) +
      moment (fun t => t) xs * (u * y + x * v) +
      moment (fun t => t * t) xs * (u * v) := by
  induction xs with
  | nil => simp [moment]; grind
  | cons sample xs ih =>
    obtain ⟨a, t⟩ := sample
    simp only [moment, ih]
    grind

/-- In a mixed component, the two cancellation equations leave an outer product. -/
theorem affine_cancellation {I J : Type} (xs : List (F × F))
    (x u : I → F) (y v : J → F)
    (h0 : moment (fun _ => 1) xs = 0) (h1 : moment (fun t => t) xs = 0)
    (i : I) (j : J) :
    moment (fun t => (x i + t * u i) * (y j + t * v j)) xs =
      moment (fun t => t * t) xs * (u i * v j) := by
  rw [affine_product_moment, h0, h1]
  grind

/-- The zero-diagonal symmetric subspace contains no nonzero outer product. -/
theorem hollow_symmetric_outer_zero {K : Type} [Lean.Grind.Field K] {I : Type}
    (x y : I → K) (symmetric : ∀ i j, x i * y j = x j * y i)
    (hollow : ∀ i, x i * y i = 0) (i j : I) : x i * y j = 0 := by
  rcases Lean.Grind.Field.of_mul_eq_zero (hollow i) with hx | hy
  · rw [hx]
    grind
  · rw [symmetric i j, hy]
    grind

end W4Review
