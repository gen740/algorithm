module
public import Proofs.ThreeTerms

@[expose] public section
namespace Archive.BlockBound
open Archive.ThreeTerms Matrix Finset Module
abbrev D := Fin 6
abbrev T := Fin 8

-- Select independent forms and put the other two at the end.
lemma select (A : Matrix T D ℚ) (L : Matrix D T ℚ) (h : L*A = 1) :
    ∃ (e : D ⊕ I ≃ T) (B : Matrix D D ℚ),
      A.submatrix (fun i => e (.inl i)) id * B = 1 := by
  classical
  have hr : A.rank = Fintype.card D := by
    apply le_antisymm (rank_le_card_width A)
    have a := rank_mul_le_right L A
    rwa [h,rank_one] at a
  obtain ⟨S,sub,sp,li⟩ := exists_linearIndependent ℚ (Set.range A.row)
  have full : Submodule.span ℚ S = ⊤ := by
    apply Submodule.eq_top_of_finrank_eq
    rw [sp,← A.rank_eq_finrank_span_row,hr,finrank_pi]
  let _ : Fintype S := (Set.finite_range A.row |>.subset sub).fintype
  let b := Basis.mk li (by simpa using full.ge)
  have card : Fintype.card D = Fintype.card S := by
    rw [← finrank_eq_card_basis b,finrank_pi]
  let w : D ≃ S := Fintype.equivOfCardEq card
  choose u hu using fun i : D => sub (w i).property
  have ui : Function.Injective u := by
    intro i j eq
    apply w.injective
    exact Subtype.ext (by rw [← hu,← hu,eq])
  let p := fun t => t ∈ Set.range u
  let e₁ : D ≃ {t // p t} := Equiv.ofInjective u ui
  have nc : Fintype.card I = Fintype.card {t // ¬p t} := by
    rw [Fintype.card_subtype_compl,← Fintype.card_congr e₁]; rfl
  let e₂ := Fintype.equivOfCardEq nc
  let e : D ⊕ I ≃ T := (Equiv.sumCongr e₁ e₂).trans (Equiv.sumCompl p)
  let M := A.submatrix (fun i => e (.inl i)) id
  have ind : LinearIndependent ℚ M.row := by
    have eq : M.row = Subtype.val ∘ w := by
      funext i
      exact hu i
    rw [eq]
    exact li.comp w w.injective
  choose v hv using fun j : D => ind.mulVec_surjective (Pi.single j 1)
  refine ⟨e,Matrix.of fun i j => v j i,?_⟩
  ext i j
  change (M *ᵥ v j) i = _
  rw [hv,one_apply,Pi.single_apply]

def fold (B : Matrix D D ℚ) (X : D → Block) (i : D) : Block :=
  Matrix.of fun a b => ∑ l, B l i * X l a b


theorem noEight (A : Matrix T D ℚ) (L : Matrix D T ℚ) (hl : L*A = 1)
    (X : D → Block) (R : P → D → ℚ)
    (span : ∀ p q : P, ∑ i, R p i * val (X i) q = if p = q then 1 else 0)
    (a b : T → V) (recover : ∀ i s u t v,
      act (X i) s u t v = ∑ j, A j i * (a j s u * b j t v)) : False := by
  obtain ⟨e,B,hm⟩ := select A L hl
  let M := A.submatrix (fun i => e (.inl i)) id
  let C := Matrix.of R
  let Z : Matrix D P ℚ := Matrix.of fun i j => val (X i) j
  let W := A * B
  refine impossible (fold B X) (fun p i => (C * Mᵀ) p i) ?_
    (fun i => a (e (.inl i))) (fun i => b (e (.inl i)))
    (a (e (.inr 0))) (b (e (.inr 0))) (a (e (.inr 1))) (b (e (.inr 1)))
    (W (e (.inr 0))) (W (e (.inr 1))) ?_
  · intro p q
    have h : C * Mᵀ * (Bᵀ * Z) = C * Z := by
      rw [Matrix.mul_assoc,← Matrix.mul_assoc Mᵀ,← transpose_mul,
        show B*M = 1 from mul_eq_one_comm.mp hm,transpose_one,Matrix.one_mul]
    exact (congrArg (fun U : Matrix P P ℚ => U p q) h).trans (span p q)
  intro i s u t v
  have eq : act (fold B X i) s u t v = ∑ j, W j i * (a j s u * b j t v) := by
    calc
      _ = ∑ l, B l i * act (X l) s u t v := by
        by_cases hs : s = t <;> simp [act,fold,hs]
      _ = _ := by
        simp only [recover,mul_sum,W,mul_apply,sum_mul]
        rw [sum_comm]
        apply sum_congr rfl
        intro j _
        apply sum_congr rfl
        intros; ring
  have coord (l : D) : W (e (.inl l)) i = if l = i then 1 else 0 :=
    (congrArg (fun U : Matrix D D ℚ => U l i) hm).trans one_apply
  rw [eq,← e.sum_comp,Fintype.sum_sum_type]
  simp [coord,I,Fin.sum_univ_two,ite_mul,add_assoc]

end Archive.BlockBound
