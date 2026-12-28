module
public import Mathlib.Tactic.Ring

public section
namespace Archive.Walsh
variable {R : Type} [CommRing R]

-- Tensor product of three sum/difference butterflies, in natural order.
structure Row (R : Type) where
  y0 : R
  y1 : R
  y2 : R
  y3 : R
  y4 : R
  y5 : R
  y6 : R
  y7 : R

def eight (z : Fin 8 → R) : Row R :=
  let a := z 0 + z 1
  let b := z 0 - z 1
  let c := z 2 + z 3
  let d := z 2 - z 3
  let e := z 4 + z 5
  let f := z 4 - z 5
  let g := z 6 + z 7
  let h := z 6 - z 7
  ⟨(a+c)+(e+g), (b+d)+(f+h), (a-c)+(e-g), (b-d)+(f-h),
   (a+c)-(e+g), (b+d)-(f+h), (a-c)-(e-g), (b-d)-(f-h)⟩

-- Six outputs plus two earlier sums. Multiplication by two is fused in the cost model.
def partial8 (z : Fin 8 → R) : Row R :=
  let a := z 4 - z 2
  let b := z 3 + z 5
  let c := z 0 + z 6
  let d := z 7 - z 1
  let e := b + c
  let h := a + d
  let hub := e + h
  let p := hub + 2*z 1
  let q := hub - 2*z 0
  let r := p - 2*z 4
  let s := q - 2*z 5
  ⟨p + 2*z 2, 2*c-r, 2*a-s, h, 2*z 3-q, 2*d-s, r-2*b, e⟩

def finish (v : Row R) : Row R :=
  ⟨v.y0, v.y1, v.y2, v.y4 + 2*v.y3, v.y4, v.y5, v.y6, 2*v.y7 - v.y0⟩

set_option maxHeartbeats 1200000 in
theorem correct (z : Fin 8 → R) : finish (partial8 z) = eight z := by
  simp only [finish, partial8, eight, Row.mk.injEq]
  repeat' first | constructor | ring

theorem reuse (z : Fin 8 → R) :
    (eight z).y0 + (eight z).y7 = 2 * (partial8 z).y7 ∧
    (eight z).y3 - (eight z).y4 = 2 * (partial8 z).y3 := by
  rw [← correct]
  simp only [finish]
  constructor <;> ring

end Archive.Walsh
