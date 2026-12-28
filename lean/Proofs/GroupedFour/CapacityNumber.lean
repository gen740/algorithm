import Std

namespace W4Hand

def capacity (r : Nat) : Nat :=
  if r ≥ 6 then 4 else if r = 5 then 2 else if r ≥ 3 then 1 else 0

theorem capacity_of_quotient {r d : Nat} (hd : d ≤ 4)
    (h : 6 - r ≤ (4 - d) * (3 - d) / 2) : d ≤ capacity r := by
  have cases : d = 0 ∨ d = 1 ∨ d = 2 ∨ d = 3 ∨ d = 4 := by omega
  rcases cases with hd0 | hd1 | hd2 | hd3 | hd4 <;> subst d
  · exact Nat.zero_le _
  · change 6 - r ≤ 3 at h
    have h3 : 3 ≤ r := by omega
    unfold capacity
    split
    · decide
    · split
      · decide
      · exact Nat.le_refl 1
  · change 6 - r ≤ 1 at h
    have h5 : 5 ≤ r := by omega
    unfold capacity
    split
    · decide
    · have hr : r = 5 := by omega
      simp [hr]
  · change 6 - r ≤ 0 at h
    have h6 : 6 ≤ r := by omega
    simp [capacity, h6]
  · change 6 - r ≤ 0 at h
    have h6 : 6 ≤ r := by omega
    simp [capacity, h6]

end W4Hand
