import Mathlib.LinearAlgebra.Matrix.Dual
import Mathlib.LinearAlgebra.Dual.Lemmas
import Mathlib.LinearAlgebra.Dimension.Constructions
import Mathlib.Data.Finset.Powerset
import Mathlib.Tactic.FinCases
import Proofs.GroupedFour.CapacityNumber

open BigOperators Function Module
open scoped Matrix

namespace W4Review

abbrev Edge := Fin 6
abbrev Vertex := Fin 4

/-- The six unordered pairs, represented by increasing endpoints. -/
def edgeL (e : Edge) : Vertex :=
  match e.val with
  | 0 | 1 | 2 => 0
  | 3 | 4 => 1
  | _ => 2

def edgeR (e : Edge) : Vertex :=
  match e.val with
  | 0 => 1
  | 1 | 3 => 2
  | _ => 3

theorem edgeL_lt_edgeR (e : Edge) : edgeL e < edgeR e := by
  fin_cases e <;> decide

private def edgeOf (i j : Vertex) : Option Edge :=
  match i.val, j.val with
  | 0, 1 | 1, 0 => some 0
  | 0, 2 | 2, 0 => some 1
  | 0, 3 | 3, 0 => some 2
  | 1, 2 | 2, 1 => some 3
  | 1, 3 | 3, 1 => some 4
  | 2, 3 | 3, 2 => some 5
  | _, _ => none

variable {F : Type*} [Field F]

def hollow (w : Edge → F) : Matrix Vertex Vertex F :=
  Matrix.of fun i j => (edgeOf i j).elim 0 w

@[simp] theorem hollow_diag (w : Edge → F) (i : Vertex) : hollow w i i = 0 := by
  fin_cases i <;> rfl

theorem hollow_symm (w : Edge → F) (i j : Vertex) :
    hollow w i j = hollow w j i := by
  fin_cases i <;> fin_cases j <;> rfl

@[simp] theorem hollow_edge (w : Edge → F) (e : Edge) :
    hollow w (edgeL e) (edgeR e) = w e := by
  fin_cases e <;> rfl

theorem hollow_injective : Injective (hollow (F := F)) := by
  intro a b hab
  ext e
  have h := congr_fun (congr_fun hab (edgeL e)) (edgeR e)
  simpa only [hollow_edge] using h

def hollowLinear : (Edge → F) →ₗ[F] Matrix Vertex Vertex F where
  toFun := hollow
  map_add' a b := by
    ext i j
    change (edgeOf i j).elim 0 (a + b) =
      (edgeOf i j).elim 0 a + (edgeOf i j).elim 0 b
    cases edgeOf i j <;> simp
  map_smul' s a := by
    ext i j
    change (edgeOf i j).elim 0 (s • a) = s * (edgeOf i j).elim 0 a
    cases edgeOf i j <;> simp

theorem hollowLinear_injective : Injective (hollowLinear (F := F)) := hollow_injective

/-- A symmetric matrix with zero diagonal cannot be a nonzero outer product. -/
theorem outer_hollow_eq_zero (x y : Vertex → F)
    (hs : ∀ i j, x i * y j = x j * y i) (hd : ∀ i, x i * y i = 0) (i j : Vertex) :
    x i * y j = 0 := by
  rcases mul_eq_zero.mp (hd i) with hx | hy
  · simp [hx]
  · rw [hs]
    simp [hy]

theorem hollow_of_outer_eq_zero (w : Edge → F) (x y : Vertex → F)
    (h : ∀ i j, hollow w i j = x i * y j) : w = 0 := by
  ext e
  have hs i j := (h i j).symm.trans ((hollow_symm w i j).trans (h j i))
  have hd i := (h i i).symm.trans (hollow_diag w i)
  simpa only [Pi.zero_apply, hollow_edge] using
    (h (edgeL e) (edgeR e)).trans (outer_hollow_eq_zero x y hs hd (edgeL e) (edgeR e))

/-- The complementary-edge block of the degree-one slice. -/
def cross (z : Vertex → F) (i : Vertex) (e : Edge) : F :=
  if i = edgeL e then z (edgeR e) else if i = edgeR e then z (edgeL e) else 0

def crossLinear : (Vertex → F) →ₗ[F] Matrix Vertex Edge F where
  toFun z := Matrix.of (cross z)
  map_add' a b := by
    ext i j
    change cross (a + b) i j = cross a i j + cross b i j
    unfold cross
    split <;> rename_i h <;> simp only [Pi.add_apply]
    split <;> simp
  map_smul' s a := by
    ext i j
    change cross (s • a) i j = s * cross a i j
    unfold cross
    split <;> rename_i h <;> simp only [Pi.smul_apply, smul_eq_mul]
    split <;> simp

theorem cross_injective : Injective (cross (F := F)) := by
  intro a b hab
  ext i
  fin_cases i
  · exact congr_fun (congr_fun hab (1 : Vertex)) (0 : Edge)
  · exact congr_fun (congr_fun hab (0 : Vertex)) (0 : Edge)
  · exact congr_fun (congr_fun hab (0 : Vertex)) (1 : Edge)
  · exact congr_fun (congr_fun hab (0 : Vertex)) (2 : Edge)

theorem crossLinear_injective : Injective (crossLinear (F := F)) := cross_injective

private theorem hollow_mulVec (w : Edge → F) (z : Vertex → F) (i : Vertex) :
    (hollow w *ᵥ z) i = w ⬝ᵥ cross z i := by
  fin_cases i <;> simp [Matrix.mulVec, dotProduct, hollow, cross,
    edgeOf, edgeL, edgeR, Fin.sum_univ_succ]

private def edgePair (e : Edge) : Finset Vertex := {edgeL e, edgeR e}

private theorem edgePair_injective : Injective edgePair := by
  intro e f
  fin_cases e <;> fin_cases f <;> decide

private theorem edges_on_card_le (T : Finset Vertex) :
    Fintype.card {e : Edge // edgeL e ∈ T ∧ edgeR e ∈ T} ≤ T.card.choose 2 := by
  let f (e : {e : Edge // edgeL e ∈ T ∧ edgeR e ∈ T}) : ↥(T.powersetCard 2) :=
    ⟨edgePair e, Finset.mem_powersetCard.mpr ⟨by
      intro x hx
      have h : x = edgeL e ∨ x = edgeR e := by simpa [edgePair] using hx
      rcases h with rfl | rfl
      · exact e.property.1
      · exact e.property.2, Finset.card_pair (ne_of_lt (edgeL_lt_edgeR e))⟩⟩
  have hf : Injective f := fun e e' h =>
    Subtype.ext (edgePair_injective (congrArg Subtype.val h))
  simpa only [Fintype.card_coe, Finset.card_powersetCard] using
    Fintype.card_le_of_injective f hf

private theorem edgeOf_some (i j : Vertex) (e : Edge) :
    edgeOf i j = some e →
      (edgeL e = i ∧ edgeR e = j) ∨ (edgeR e = i ∧ edgeL e = j) := by
  fin_cases i <;> fin_cases j <;> fin_cases e <;> decide

private theorem hollow_on_zero (T : Finset Vertex) (w : Edge → F)
    (hw : ∀ e, edgeL e ∈ T → edgeR e ∈ T → w e = 0)
    {i j : Vertex} (hi : i ∈ T) (hj : j ∈ T) : hollow w i j = 0 := by
  change (edgeOf i j).elim 0 w = 0
  cases h : edgeOf i j with
  | none => rfl
  | some e =>
    rcases edgeOf_some i j e h with ⟨hL, hR⟩ | ⟨hR, hL⟩
    · exact hw e (hL ▸ hi) (hR ▸ hj)
    · exact hw e (hL ▸ hj) (hR ▸ hi)

private def hollowForm (w : Edge → F) : (Vertex → F) →ₗ[F] (Vertex → F) →ₗ[F] F :=
  (dotProductEquiv F Vertex).toLinearMap.comp (Matrix.toLin' (hollow w))

private theorem hollowForm_coord (w : Edge → F) (i j : Vertex) :
    hollowForm w (Pi.single i 1) (Pi.single j 1) = hollow w j i := by
  change (Matrix.toLin' (hollow w) (Pi.single i 1)) ⬝ᵥ (Pi.single j 1) = _
  simp only [Matrix.toLin'_apply, Matrix.mulVec_single_one, dotProduct_single_one,
    Matrix.col_apply]

private theorem hollowForm_flip (w : Edge → F) : (hollowForm w).flip = hollowForm w := by
  apply (Pi.basisFun F Vertex).ext
  intro i
  apply (Pi.basisFun F Vertex).ext
  intro j
  simp only [LinearMap.flip_apply, Pi.basisFun_apply, hollowForm_coord]
  exact hollow_symm w i j

private theorem zero_of_quotient_representatives {ι V W : Type*}
    [AddCommGroup V] [Module F V] [AddCommGroup W] [Module F W]
    (L : Submodule F V) (b : Basis ι F (V ⧸ L)) (v : ι → V)
    (hb : ∀ i, L.mkQ (v i) = b i) (f : V →ₗ[F] W)
    (hL : L ≤ f.ker) (h : ∀ i, f (v i) = 0) : f = 0 := by
  let g := L.liftQ f hL
  have hg : g = 0 := b.ext fun i => by
    rw [← hb, LinearMap.zero_apply]
    exact h i
  ext x
  exact LinearMap.congr_fun hg (L.mkQ x)

/-- A degree-one slice family whose rows use a fixed edge space has the
capacity prescribed by the symmetric hollow quotient bound. -/
theorem capacity_bound (L : Submodule F (Vertex → F)) (S : Submodule F (Edge → F))
    (h : ∀ z ∈ L, ∀ i, cross z i ∈ S) :
    finrank F L ≤ W4Hand.capacity (finrank F S) := by
  classical
  let v₀ := Pi.basisFun F Vertex
  let v := L.mkQ ∘ v₀
  obtain ⟨ι, a, ha, hspan, hind⟩ := exists_linearIndependent' F v
  have hv : Submodule.span F (Set.range v) = ⊤ := by
    rw [show Set.range v = L.mkQ '' Set.range v₀ from Set.range_comp _ _,
      ← Submodule.map_span, v₀.span_eq, Submodule.map_top]
    exact LinearMap.range_eq_top.mpr L.mkQ_surjective
  let b : Basis ι F ((Vertex → F) ⧸ L) := Basis.mk hind (by rw [hspan, hv])
  have hb (i : ι) : L.mkQ (v₀ (a i)) = b i := by
    exact (Basis.mk_apply hind (by rw [hspan, hv]) i).symm
  let : Fintype ι := Fintype.ofInjective a ha
  let T : Finset Vertex := Finset.univ.image a
  have hT (i : ι) : a i ∈ T := Finset.mem_image_of_mem _ (Finset.mem_univ i)
  have cardT : T.card = finrank F ((Vertex → F) ⧸ L) := by
    rw [finrank_eq_card_basis b]
    simpa only [Finset.card_univ] using Finset.card_image_of_injective Finset.univ ha
  let N := S.dualAnnihilator
  let coeff : N →ₗ[F] (Edge → F) :=
    (dotProductEquiv F Edge).symm.toLinearMap.comp N.subtype
  let J := {e : Edge // edgeL e ∈ T ∧ edgeR e ∈ T}
  let r : N →ₗ[F] (J → F) :=
    { toFun := fun q j => coeff q j
      map_add' := fun q q' => by ext j; simp
      map_smul' := fun s q => by ext j; simp }
  have rzero (q : N) (hq : r q = 0) : q = 0 := by
    let w := coeff q
    let B := hollowForm w
    have hdot : dotProductEquiv F Edge w = q.val :=
      (dotProductEquiv F Edge).apply_symm_apply q.val
    have hker : L ≤ B.ker := by
      intro z hz
      rw [LinearMap.mem_ker]
      have hz' : Matrix.toLin' (hollow w) z = 0 := by
        ext i
        simp only [Matrix.toLin'_apply, Pi.zero_apply]
        rw [hollow_mulVec]
        change (dotProductEquiv F Edge w) (cross z i) = 0
        rw [hdot]
        exact (Submodule.mem_dualAnnihilator _).mp q.property _ (h z hz i)
      change dotProductEquiv F Vertex (Matrix.toLin' (hollow w) z) = 0
      rw [hz', map_zero]
    have hB (i : ι) : B (v₀ (a i)) = 0 := by
      apply zero_of_quotient_representatives L b (v₀ ∘ a) hb
      · intro z hz
        rw [LinearMap.mem_ker, ← LinearMap.flip_apply]
        change (hollowForm w).flip z (v₀ (a i)) = 0
        rw [hollowForm_flip]
        exact LinearMap.congr_fun (LinearMap.mem_ker.mp (hker hz)) _
      · intro j
        change B (v₀ (a i)) (v₀ (a j)) = 0
        simp only [B, v₀, Pi.basisFun_apply, hollowForm_coord]
        refine hollow_on_zero T w (fun e hL hR => ?_) (hT j) (hT i)
        exact congr_fun hq (⟨e, hL, hR⟩ : J)
    have hBz : B = 0 := zero_of_quotient_representatives L b (v₀ ∘ a) hb B hker hB
    have hwz : w = 0 := by
      funext e
      have hh : B (Pi.single (edgeR e) 1) (Pi.single (edgeL e) 1) = 0 := by
        rw [hBz]
        rfl
      simpa only [B, hollowForm_coord, hollow_edge, Pi.zero_apply] using hh
    apply Subtype.ext
    rw [← hdot, hwz, map_zero]
    simp
  have inj : Injective r := by
    intro q q' hqq'
    apply sub_eq_zero.mp
    apply rzero
    rw [map_sub, hqq', sub_self]
  have hdim : finrank F N ≤ T.card.choose 2 := by
    have hl := LinearMap.finrank_le_finrank_of_injective inj
    rw [Module.finrank_fintype_fun_eq_card] at hl
    exact hl.trans (edges_on_card_le T)
  rw [cardT, Nat.choose_two_right] at hdim
  have dimL := L.finrank_quotient_add_finrank
  have dimS := Subspace.finrank_add_finrank_dualAnnihilator_eq S
  simp only [Module.finrank_fintype_fun_eq_card, Fintype.card_fin] at dimL dimS
  have hf : finrank F ((Vertex → F) ⧸ L) = 4 - finrank F L := by omega
  have hn : finrank F N = 6 - finrank F S := by
    change finrank F S.dualAnnihilator = _
    omega
  rw [hf, hn, Nat.sub_sub] at hdim
  have hdsub : 4 - (finrank F L + 1) = 3 - finrank F L := by omega
  rw [hdsub] at hdim
  exact W4Hand.capacity_of_quotient (by omega) hdim

end W4Review
