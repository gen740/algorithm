module
public import Proofs.Rank
public section
namespace Archive.MixedBound

-- A filter tap i with derivative u times signal j with derivative v contributes
-- at position s and derivative k. The signal axis has 7 positions × 3 components.
theorem lower {K T : Type} [Field K] [Fintype T]
    (a : T → Fin 4 × Fin 3 → K) (b : T → Fin 7 × Fin 3 → K)
    (c : Fin 4 × Fin 4 → T → K)
    (h : ∀ i u j v s k, ∑ t, c (s,k) t * (a t (i,u) * b t (j,v)) =
      if (j : Fin 7).val = (i : Fin 4).val + (s : Fin 4).val then
        Archive.aff u v k else 0) :
    21 ≤ Fintype.card T := by
  let left : Fin 7 × Fin 3 → Fin 4 × Fin 3 := fun x => (⟨min x.1.val 3, by omega⟩, 0)
  let out : Fin 7 × Fin 3 → Fin 4 × Fin 4 :=
    fun x => (⟨x.1.val - 3, by omega⟩, ⟨x.2.val, by omega⟩)
  have card : Fintype.card (Fin 7 × Fin 3) = 21 := by simp
  rw [← card]
  apply Archive.lower a (fun t y => c y t) (fun x t => b t x) left out
  intro x y
  have step := h (left y).1 (left y).2 x.1 x.2 (out y).1 (out y).2
  rw [← show (∑ t, c (out y) t * (a t (left y) * b t x)) =
        ∑ t, b t x * (a t (left y) * c (out y) t) from
      Finset.sum_congr rfl (fun _ _ => by ring)]
  rw [step]
  simp only [Archive.aff, left, out, Prod.ext_iff, Fin.ext_iff, Fin.val_zero, Nat.zero_add, true_or, true_and]
  split_ifs <;> first | rfl | omega

end Archive.MixedBound
