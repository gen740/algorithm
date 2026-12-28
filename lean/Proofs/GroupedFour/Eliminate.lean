import Mathlib.LinearAlgebra.Matrix.Rank

namespace W4Review
open Finset
abbrev Mask := Fin 16

def partition (i j k : Mask) : Prop :=
  (i.val ||| j.val ||| k.val) = 15 ∧ (i.val &&& j.val) = 0 ∧
    (j.val &&& k.val) = 0 ∧ (k.val &&& i.val) = 0

instance (i j k : Mask) : Decidable (partition i j k) := by unfold partition; infer_instance

def degree (i : Mask) : ℕ :=
  ![0,1,1,2,1,2,2,3,1,2,2,3,2,3,3,4] i

def high : Finset Mask := {15,14,13,11,7}

set_option maxRecDepth 8000
set_option maxHeartbeats 3000000

theorem deg_high : ∀ i, i ∈ high ↔ 2 < degree i := by decide +kernel
theorem witness : ∀ i ∈ high, ∃ j : Mask, degree j ≤ 1 ∧
    degree i + degree j = 4 ∧ partition i j 0 := by decide +kernel

theorem total : ∀ i j k, partition i j k → degree i + degree j + degree k = 4 := by
  decide +kernel

theorem rotate (i j k : Mask) : partition i j k ↔ partition k i j := by
  unfold partition
  rw [Nat.or_assoc, Nat.or_comm k.val, Nat.or_assoc, Nat.or_comm k.val j.val]
  tauto

variable {F I : Type} [Field F] [DecidableEq I]

def Matches (s : Finset I) (a b c : I → Mask → F) (A B C : Mask → Prop) : Prop :=
  ∀ i j k, A i → B j → C k → 4 ≤ degree i + degree j + degree k →
    ∑ t ∈ s, a t i * b t j * c t k = if partition i j k then 1 else 0

omit [DecidableEq I] in
theorem Matches.cycle {s : Finset I} {a b c : I → Mask → F} {A B C : Mask → Prop}
    (h : Matches s a b c A B C) : Matches s b c a B C A := by
  intro j k i hj hk hi hd
  simp only [rotate j k i]
  rw [← h i j k hi hj hk (by omega)]
  exact sum_congr rfl fun t _ => by ring

def low (i : Mask) := degree i ≤ 2

def Tri (s : Finset I) (a : I → Mask → F) (u : Finset Mask) : Prop :=
  ∀ i ∈ u, ∃ w : I → F, ∀ l ∈ u, degree i ≤ degree l →
    ∑ t ∈ s, a t l * w t = if l = i then 1 else 0

theorem peel_aux (B C : Mask → Prop)
    (u : Finset Mask) (hu : u ⊆ high) (s : Finset I) (a b c : I → Mask → F)
    (tri : Tri s a u)
    (hzero : ∀ l ∈ u, ∀ m n, B m → C n → 4 < degree l + degree m + degree n →
      ∑ t ∈ s, a t l * b t m * c t n = 0)
    (h : Matches s a b c low B C) :
    ∃ (s' : Finset I) (a' : I → Mask → F), s'.card + u.card = s.card ∧
      Matches s' a' b c low B C := by
  classical
  induction u using Finset.strongInductionOn generalizing s a with
  | _ u ih =>
    by_cases he : u = ∅
    · subst u
      exact ⟨s, a, by simp, by simpa [Matches] using h⟩
    obtain ⟨i, hi, hmax⟩ := exists_max_image u degree (nonempty_iff_ne_empty.mpr he)
    obtain ⟨w, hw⟩ := tri i hi
    obtain ⟨p, hps, hn⟩ : ∃ p ∈ s, a p i ≠ 0 := by
      by_contra! hz
      have eq : ∑ t ∈ s, a t i * w t = 0 :=
        sum_eq_zero fun t ht => by rw [hz t ht, zero_mul]
      simpa [eq] using hw i hi le_rfl
    let a' := fun t l => a t l - (a p l / a p i) * a t i
    have step (l : Mask) (v : I → F) (hv : ∑ t ∈ s, a t i * v t = 0) :
        ∑ t ∈ s.erase p, a' t l * v t = ∑ t ∈ s, a t l * v t := by
      rw [sum_erase _ (by simp [a', hn])]
      simp only [a', sub_mul, mul_assoc, sum_sub_distrib, ← mul_sum, hv, mul_zero, sub_zero]
    have tri' : Tri (s.erase p) a' (u.erase i) := by
      intro j hj
      obtain ⟨v, hv⟩ := tri j (mem_of_mem_erase hj)
      refine ⟨v, fun l hl hd => ?_⟩
      have hzero := hv i hi (hmax j (mem_of_mem_erase hj))
      rw [ite_eq_right (Ne.symm (mem_erase.mp hj).1)] at hzero
      rw [step l v hzero, hv l (mem_of_mem_erase hl) hd]
    have hnxt : Matches (s.erase p) a' b c low B C := by
      intro l m n hl hm hnn hdeg
      have hlarge := (deg_high i).mp (hu hi)
      have hlt : degree l < degree i := by unfold low at hl; omega
      have hz := hzero i hi m n hm hnn (by omega)
      simp only [mul_assoc] at hz ⊢
      rw [step l (fun t => b t m * c t n) hz]
      simpa only [mul_assoc] using h l m n hl hm hnn hdeg
    have hz' : ∀ l ∈ u.erase i, ∀ m n, B m → C n → 4 < degree l + degree m + degree n →
        ∑ t ∈ s.erase p, a' t l * b t m * c t n = 0 := by
      intro l hl m n hm hnn hd
      have hle := hmax l (mem_of_mem_erase hl)
      have hz := hzero i hi m n hm hnn (by omega)
      simp only [mul_assoc] at hz ⊢
      rw [step l (fun t => b t m * c t n) hz]
      simpa only [mul_assoc] using hzero l (mem_of_mem_erase hl) m n hm hnn hd
    obtain ⟨s', a'', hcard, hfinal⟩ := ih _ (erase_ssubset hi)
      (Subset.trans (erase_subset _ _) hu) _ _ tri' hz' hnxt
    rw [card_erase_of_mem hi, card_erase_of_mem hps] at hcard
    have hu0 := card_pos.mpr ⟨i, hi⟩
    have hs0 := card_pos.mpr ⟨p, hps⟩
    exact ⟨s', a'', by omega, hfinal⟩

theorem uniqueMask : ∀ i j l, partition i j 0 → partition l j 0 → l = i := by
  decide +kernel

theorem peel {s : Finset I} {a b c : I → Mask → F} {B C : Mask → Prop}
    (hb : ∀ i, low i → B i) (hc : C 0)
    (h : Matches s a b c (fun _ => True) B C) :
    ∃ (s' : Finset I) (a' : I → Mask → F), s'.card + 5 = s.card ∧
      Matches s' a' b c low B C := by
  have tri : Tri s a high := by
    intro i hi
    obtain ⟨j, hj, hd, hp⟩ := witness i hi
    refine ⟨fun t => b t j * c t 0, ?_⟩
    intro l _ hl
    have hw := h l j 0 trivial (hb j (by unfold low; omega)) hc (by omega)
    simp only [mul_assoc] at hw
    rw [hw]
    by_cases he : l = i
    · subst l; simp [hp]
    · simp [he, show ¬ partition l j 0 from fun h' => he (uniqueMask i j l hp h')]
  have hc5 : high.card = 5 := by decide
  rw [← hc5]
  apply peel_aux B C high (by exact Subset.rfl) s a b c tri
  · intro l _ m n hm hn hd
    rw [h l m n trivial hm hn (by omega), ite_eq_right]
    intro hp
    have := total l m n hp
    omega
  · exact fun i j k _ => h i j k trivial

theorem eliminate {s : Finset I} {a b c : I → Mask → F}
    (h : Matches s a b c (fun _ => True) (fun _ => True) (fun _ => True)) :
    ∃ (s' : Finset I) (a' b' c' : I → Mask → F), s'.card + 15 = s.card ∧
      Matches s' a' b' c' low low low := by
  obtain ⟨s₁, a', h₁, hA⟩ := peel (fun _ _ => trivial) trivial h
  obtain ⟨s₂, b', h₂, hB⟩ := peel (fun _ _ => trivial) (show low 0 by unfold low; decide) hA.cycle
  obtain ⟨s₃, c', h₃, hC⟩ := peel (fun _ h => h) (show low 0 by unfold low; decide) hB.cycle
  exact ⟨s₃, a', b', c', by omega, hC.cycle⟩
end W4Review
