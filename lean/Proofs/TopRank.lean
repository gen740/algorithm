module
public import Proofs.TopPeel
public import Mathlib.LinearAlgebra.Vandermonde

@[expose] public section
namespace Archive.TopRank
open Finset Archive.TopPeel
variable {X Y O K : Type} [Field K] [DecidableEq X] [DecidableEq Y] [DecidableEq O]
  {x₀ : X} {y₀ : Y} {f : X → Y → O} {L R : Finset O}

lemma sumExtra (L : Finset O) (e k : O) (u : K) :
    (∑ t : ↥L, (δ e t.val : K) * u * δ t.val k) = if e ∈ L then u * δ e k else 0 := by
  rw [← sum_subtype L (fun _ => Iff.rfl) (fun j => (δ e j : K) * u * δ j k)]
  by_cases h : e = k <;> simp [δ,ite_mul,h]

variable [Fintype O]

-- Distinct multiplicative labels on the outputs give one product per output.
omit [DecidableEq X] [DecidableEq Y] in
lemma weights (U : X → K) (V : Y → K) (W : O → K)
    (inj : Function.Injective W) (mul : ∀ x y, W (f x y) = U x * V y) :
    ∃ C : Fin (Fintype.card O) → O → K, ∀ x y k,
      (∑ t : Fin (Fintype.card O), U x ^ t.val * V y ^ t.val * C t k) = δ (f x y) k := by
  let e := Fintype.equivFin O
  let M := Matrix.vandermonde (W ∘ e.symm)
  have unit : IsUnit M.det := isUnit_iff_ne_zero.mpr
    (Matrix.det_vandermonde_ne_zero_iff.mpr (inj.comp e.symm.injective))
  refine ⟨fun t k => M⁻¹ t (e k),?_⟩
  intro x y k
  have h := congrArg (fun A : Matrix _ _ K => A (e (f x y)) (e k)) (M.mul_nonsing_inv unit)
  simpa [Matrix.mul_apply,M,Matrix.vandermonde_apply,mul,mul_pow,Matrix.one_apply,δ] using h

theorem upper (x₀ : X) (y₀ : Y) (L R : Finset O) (U : X → K) (V : Y → K) (W : O → K)
    (inj : Function.Injective W) (mul : ∀ x y, W (f x y) = U x * V y) :
    Plan K x₀ y₀ f L R (Fintype.card O + L.card + R.card) := by
  obtain ⟨C,eq⟩ := weights U V W inj mul
  let T := Fin (Fintype.card O) ⊕ ↥L ⊕ ↥R
  let a : T → X ⊕ O → K :=
    Sum.elim (fun t => Sum.elim (fun x => U x ^ t.val) (fun _ => 0))
      (Sum.elim (fun e => Sum.elim (fun _ => 0) (fun g => δ g e.val))
        (fun _ => Sum.elim (fun x => δ x x₀) (fun _ => 0)))
  let b : T → Y ⊕ O → K :=
    Sum.elim (fun t => Sum.elim (fun y => V y ^ t.val) (fun _ => 0))
      (Sum.elim (fun _ => Sum.elim (fun y => δ y y₀) (fun _ => 0))
        (fun e => Sum.elim (fun _ => 0) (fun g => δ g e.val)))
  let c : T → O → K :=
    Sum.elim C (Sum.elim (fun e k => δ e.val k) (fun e k => δ e.val k))
  refine ⟨T,inferInstance,a,b,c,by simp [T,add_assoc],?_⟩
  intro x y k
  cases x <;> cases y <;>
    simp only [coef,T,Fintype.sum_sum_type,a,b,c,Sum.elim_inl,Sum.elim_inr,
      spec,eq,mul_zero,zero_mul,sum_const_zero,add_zero,zero_add]
  · simp only [mul_comm (δ _ x₀ : K) (δ _ _),sumExtra]
  · exact sumExtra _ _ _ _

theorem minimum (U : X → K) (V : Y → K) (W : O → K)
    (inj : Function.Injective W) (mul : ∀ x y, W (f x y) = U x * V y)
    (hit : Witness x₀ y₀ f (L ∪ R)) :
    IsLeast {r | Plan K x₀ y₀ f L R r} (Fintype.card O + L.card + R.card) :=
  ⟨upper x₀ y₀ L R U V W inj mul,fun _ p => bound hit p⟩

end Archive.TopRank
