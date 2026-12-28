module
public import Proofs.Forest
public import Mathlib.LinearAlgebra.Dimension.StrongRankCondition

@[expose] public section
namespace Archive.ForestUpper
open Submodule Module
variable {X K : Type} [Field K]
def outer (u v : X → K) (x y : X) := u x * v y
def mix (u v : X → K) := outer u v + outer v u

lemma shift (z w : X → K) :
    mix z w = outer (z+w) (z+w) - outer z z - outer w w := by
  funext x y
  simp [mix,outer]
  ring

lemma half (two : (2:K) ≠ 0) (u v : X → K) :
    mix u v = (2:K)⁻¹ • (outer (u+v) (u+v) - outer (u-v) (u-v)) := by
  funext x y
  simp [mix,outer]
  field_simp
  ring

-- z, u, a and b are arbitrary linear input forms, including coordinate
-- projections. Every target is in the linear span of one shared product list.
theorem upper [Fintype X] {V E Z A B : Type} [Fintype V] [Fintype E]
    [Fintype Z] [Fintype A] [Fintype B] (two : (2:K) ≠ 0)
    (z : X → K) (u : V → X → K) (l r : E → V) (iso : Z → V)
    (cover : ∀ i, (∃ e, l e = i ∨ r e = i) ∨ ∃ j, iso j = i)
    (a : A → X → K) (b : B → X → K) :
    ∃ (T : Type) (_ : Fintype T) (p q : T → X → K),
      Fintype.card T ≤ 1 + Fintype.card V + 2 * Fintype.card E +
        Fintype.card Z + Fintype.card A + Fintype.card B ∧
      let M := span K (Set.range fun t => outer (p t) (q t))
      outer z z ∈ M ∧ (∀ i, mix z (u i) ∈ M) ∧
      (∀ e, mix (u (l e)) (u (r e)) ∈ M) ∧
      (∀ i, outer (a i) z ∈ M) ∧ (∀ j, outer z (b j) ∈ M) := by
  classical
  let W := E ⊕ E ⊕ Z
  let w : W → X → K := Sum.elim (fun e => u (l e) + u (r e))
    (Sum.elim (fun e => u (l e) - u (r e)) (fun i => u (iso i)))
  have back : span K (Set.range w) ≤ span K (Set.range u) := by
    apply span_le.mpr
    rintro _ ⟨(e|e|i),rfl⟩
    · exact add_mem (subset_span ⟨l e,rfl⟩) (subset_span ⟨r e,rfl⟩)
    · exact sub_mem (subset_span ⟨l e,rfl⟩) (subset_span ⟨r e,rfl⟩)
    · exact subset_span ⟨iso i,rfl⟩
  have gen (i) : u i ∈ span K (Set.range w) := by
    rcases cover i with ⟨e,h⟩|⟨j,rfl⟩
    · have hp : u (l e) + u (r e) ∈ span K (Set.range w) := subset_span ⟨.inl e,rfl⟩
      have hm : u (l e) - u (r e) ∈ span K (Set.range w) := subset_span ⟨.inr (.inl e),rfl⟩
      rcases h with rfl|rfl
      · have h := smul_mem _ (2:K)⁻¹ (add_mem hp hm)
        rwa [show u (l e)+u (r e)+(u (l e)-u (r e)) = (2:K) • u (l e) by
          rw [two_smul]; abel, inv_smul_smul₀ two] at h
      · have h := smul_mem _ (2:K)⁻¹ (sub_mem hp hm)
        rwa [show u (l e)+u (r e)-(u (l e)-u (r e)) = (2:K) • u (r e) by
          rw [two_smul]; abel, inv_smul_smul₀ two] at h
    · exact subset_span ⟨.inr (.inr j),rfl⟩
  let d := finrank K (span K (Set.range w))
  obtain ⟨f,inside,sp,_⟩ := exists_fun_fin_finrank_span_eq K (Set.range w)
  have hd : d ≤ Fintype.card V := (Submodule.finrank_mono back).trans (finrank_range_le_card u)
  let T := Unit ⊕ Fin d ⊕ W ⊕ A ⊕ B
  let form (a' : A → X → K) (b' : B → X → K) : T → X → K :=
    Sum.elim (fun _ => z) (Sum.elim (fun i => z + f i) (Sum.elim w (Sum.elim a' b')))
  let p := form a (fun _ => z)
  let q := form (fun _ => z) b
  let M := span K (Set.range fun t => outer (p t) (q t))
  have unit : outer z z ∈ M := subset_span ⟨.inl (),rfl⟩
  have raw (i) : outer (w i) (w i) ∈ M := subset_span ⟨.inr (.inr (.inl i)),rfl⟩
  refine ⟨T,inferInstance,p,q,?_,unit,?_,?_,fun i => subset_span ⟨.inr (.inr (.inr (.inl i))),rfl⟩,
    fun j => subset_span ⟨.inr (.inr (.inr (.inr j))),rfl⟩⟩
  · simp [T,W]
    omega
  · intro i
    have g := gen i
    rw [← sp] at g
    change mix z (u i) ∈ M
    generalize u i = t at g ⊢
    induction g using Submodule.span_induction with
    | mem x hx =>
      obtain ⟨t,rfl⟩ := hx
      obtain ⟨j,hj⟩ := inside t
      rw [shift]
      exact M.sub_mem (M.sub_mem (subset_span ⟨.inr (.inl t),rfl⟩) unit) (hj ▸ raw j)
    | zero =>
      rw [show mix z 0 = 0 by funext i j; simp [mix,outer]]
      exact M.zero_mem
    | add x y _ _ hx hy =>
      rw [show mix z (x+y) = mix z x + mix z y by funext i j; simp [mix,outer]; ring]
      exact M.add_mem hx hy
    | smul c x _ hx =>
      rw [show mix z (c • x) = c • mix z x by funext i j; simp [mix,outer]; ring]
      exact M.smul_mem _ hx
  · intro e
    rw [half two]
    exact M.smul_mem _ (M.sub_mem (raw (.inl e)) (raw (.inr (.inl e))))
end Archive.ForestUpper
