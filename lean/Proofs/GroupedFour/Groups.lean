import Proofs.GroupedFour.Split

open scoped BigOperators
open Module Submodule Matrix

namespace W4Review

variable {F I : Type} [Field F]

/-- Span of the block matrices belonging to a group of summands. -/
def family (s t : I → E F) (x y : I → V F) (p : Finset I) : Submodule F (Block F) :=
  span F (Set.range (fun i : ↥p => block (s i) (t i) (x i) (y i)))

def fullFamily (s t : I → E F) (x y : I → V F) : Submodule F (Block F) :=
  span F (Set.range (fun i => block (s i) (t i) (x i) (y i)))

private theorem spanOn_eq_span {D : Type} [AddCommGroup D] [Module F D]
    (v : I → D) (p : Finset I) :
    Component.spanOn F v p = span F (Set.range (fun i : ↥p => v i)) := by
  apply le_antisymm
  · apply Finset.sup_le
    intro i hi
    exact (Submodule.span_singleton_le_iff_mem _ _).mpr
      (Submodule.subset_span ⟨⟨i,hi⟩, rfl⟩)
  · apply Submodule.span_le.mpr
    rintro _ ⟨⟨i,hi⟩, rfl⟩
    exact Component.mem_spanOn hi

theorem family_eq_spanOn (s t : I → E F) (x y : I → V F) (p : Finset I) :
    family s t x y p = Component.spanOn F (fun i => block (s i) (t i) (x i) (y i)) p :=
  (spanOn_eq_span (F := F) (fun i : I => block (s i) (t i) (x i) (y i)) p).symm

theorem family_univ [Fintype I] (s t : I → E F) (x y : I → V F) :
    family s t x y Finset.univ = fullFamily s t x y := by
  unfold family fullFamily
  apply congrArg (span F)
  ext a
  constructor
  · rintro ⟨i,rfl⟩
    exact ⟨i,rfl⟩
  · rintro ⟨i,rfl⟩
    exact ⟨⟨i,Finset.mem_univ i⟩,rfl⟩

theorem proj_family (s t : I → E F) (x y : I → V F) (p : Finset I) :
    proj (family s t x y p) =
      Component.spanOn F (fun i => Matrix.vecMulVec (s i) (t i)) p := by
  rw [proj, family, Submodule.map_span, spanOn_eq_span]
  apply congrArg (span F)
  ext z
  constructor
  · rintro ⟨_, ⟨i,rfl⟩, rfl⟩
    exact ⟨i,rfl⟩
  · rintro ⟨i,rfl⟩
    exact ⟨_, ⟨i,rfl⟩, rfl⟩

theorem proj_family_zero (s t : I → E F) (x y : I → V F) (p : Finset I)
    (h : ∀ i ∈ p, s i = 0 ∨ t i = 0) : proj (family s t x y p) = ⊥ := by
  rw [proj_family]
  apply le_bot_iff.mp
  apply Finset.sup_le
  intro i hi
  apply (Submodule.span_singleton_le_iff_mem _ _).mpr
  have hz : Matrix.vecMulVec (s i) (t i) = 0 := by
    ext a b
    change s i a * t i b = 0
    rcases h i hi with hs | ht <;> simp [*]
  change Matrix.vecMulVec (s i) (t i) ∈ (⊥ : Submodule F (Z F))
  rw [hz]
  exact Submodule.zero_mem _

private theorem proj_sup {A B : Type} [AddCommGroup A] [Module F A] [AddCommGroup B]
    [Module F B] (S T : Submodule F (A × B)) : proj (S ⊔ T) = proj S ⊔ proj T := by
  exact Submodule.map_sup _ _ _

private theorem iSup_subtype_eq_sup {D : Type} [AddCommGroup D] [Module F D]
    (W : I → Submodule F D) (P : Finset I) : (⨆ i : ↥P, W i) = P.sup W := by
  rw [Finset.sup_eq_iSup]
  exact iSup_subtype

private theorem dim_iSup_le {D : Type} [AddCommGroup D] [Module F D] [FiniteDimensional F D]
    [Fintype I] (W : I → Submodule F D) : finrank F (⨆ i, W i : Submodule F D) ≤
      ∑ i, finrank F (W i) := by
  rw [← Component.sumMap_range, ← Module.finrank_pi_fintype]
  exact LinearMap.finrank_range_le _

private theorem rankOne_ne_zero {u v : E F} (hu : u ≠ 0) (hv : v ≠ 0) :
    Matrix.vecMulVec u v ≠ 0 := by
  obtain ⟨i,hi⟩ : ∃ i, u i ≠ 0 := by simpa [funext_iff] using hu
  obtain ⟨j,hj⟩ : ∃ j, v j ≠ 0 := by simpa [funext_iff] using hv
  intro h
  exact mul_ne_zero hi hj (congrArg (fun A : Z F => A i j) h)

private theorem spanOn_pos {D : Type} [AddCommGroup D] [Module F D] [FiniteDimensional F D]
    (v : I → D) (p : Finset I) {i : I} (hi : i ∈ p) (hvi : v i ≠ 0) :
    0 < finrank F (Component.spanOn F v p) := by
  apply Submodule.one_le_finrank_iff.mpr
  intro heq
  have h := Component.mem_spanOn (F := F) (v := v) hi
  rw [heq] at h
  exact hvi (by simpa using h)

/-- Separate one-sided and zero projections, and partition the mixed terms. -/
structure Grouping (s t : I → E F) (x y : I → V F) where
  P : Finset I
  Q : Finset I
  R : Finset I
  J : Finset (Finset I)
  p_spec : ∀ i ∈ P, t i = 0 ∧ s i ≠ 0
  q_spec : ∀ i ∈ Q, s i = 0 ∧ t i ≠ 0
  r_spec : ∀ i ∈ R, s i = 0 ∧ t i = 0
  mixed : ∀ p ∈ J, p.Nonempty ∧ ∀ i ∈ p, s i ≠ 0 ∧ t i ≠ 0
  cover : fullFamily s t x y =
    family s t x y P ⊔ family s t x y Q ⊔ family s t x y R ⊔
      ⨆ p : ↥J, family s t x y p
  direct : J.SupIndep (fun p => proj (family s t x y p))
  shape_pos : ∀ p : ↥J, 0 < finrank F (Component.spanOn F s p) ∧
    0 < finrank F (Component.spanOn F t p) ∧ 0 < finrank F (proj (family s t x y p))
  shape : ∀ p : ↥J, finrank F (Component.spanOn F s p) + finrank F (Component.spanOn F t p) ≤
    finrank F (proj (family s t x y p)) + 1
  rank_sum : (∑ p : ↥J, finrank F (proj (family s t x y p))) =
    finrank F (proj (fullFamily s t x y))
  left_total : 6 ≤ ∑ p : ↥J, finrank F (Component.spanOn F s p)
  right_total : 6 ≤ ∑ p : ↥J, finrank F (Component.spanOn F t p)
  rank_ge : 6 ≤ finrank F (proj (fullFamily s t x y))

/-- Make this decomposition from spanning blocks satisfying the required slices. -/
theorem exists_grouping [Fintype I] [DecidableEq I]
    (s t : I → E F) (x y : I → V F) (req : Required (fullFamily s t x y)) :
    Nonempty (Grouping s t x y) := by
  classical
  let z := fun i => Matrix.vecMulVec (s i) (t i)
  let L := Component.spanOn F s
  let Rr := Component.spanOn F t
  let M := Component.spanOn F z
  let P : Finset I := Finset.univ.filter fun i => t i = 0 ∧ s i ≠ 0
  let Q : Finset I := Finset.univ.filter fun i => s i = 0 ∧ t i ≠ 0
  let R : Finset I := Finset.univ.filter fun i => s i = 0 ∧ t i = 0
  let A : Finset I := Finset.univ.filter fun i => s i ≠ 0 ∧ t i ≠ 0
  have hp : ∀ i ∈ P, t i = 0 ∧ s i ≠ 0 := fun _ hi => (Finset.mem_filter.mp hi).2
  have hq : ∀ i ∈ Q, s i = 0 ∧ t i ≠ 0 := fun _ hi => (Finset.mem_filter.mp hi).2
  have hr : ∀ i ∈ R, s i = 0 ∧ t i = 0 := fun _ hi => (Finset.mem_filter.mp hi).2
  have ha : ∀ i ∈ A, s i ≠ 0 ∧ t i ≠ 0 := fun _ hi => (Finset.mem_filter.mp hi).2
  obtain ⟨J,hJA,hJne,hind,hshape⟩ := Component.exists_partition A s t
    (fun i hi => rankOne_ne_zero (ha i hi).1 (ha i hi).2)
  have hmixed : ∀ p ∈ J, p.Nonempty ∧ ∀ i ∈ p, s i ≠ 0 ∧ t i ≠ 0 := by
    intro p hp
    exact ⟨hJne p hp, fun i hi => ha i (hJA ▸ Finset.mem_biUnion.mpr ⟨p,hp,hi⟩)⟩
  have hunion : P ∪ Q ∪ R ∪ A = Finset.univ := by
    ext i
    by_cases hs : s i = 0 <;> by_cases ht : t i = 0 <;> simp [P,Q,R,A,hs,ht]
  have hcover : fullFamily s t x y =
      family s t x y P ⊔ family s t x y Q ⊔ family s t x y R ⊔
        ⨆ p : ↥J, family s t x y p := by
    rw [← family_univ, ← hunion]
    simp only [family_eq_spanOn]
    rw [iSup_subtype_eq_sup, ← Component.spanOn_biUnion, hJA]
    unfold Component.spanOn
    simp only [Finset.sup_union]
  have hPU : proj (fullFamily s t x y) = J.sup M := by
    rw [hcover, proj_sup, proj_sup, proj_sup, proj_iSup]
    rw [proj_family_zero s t x y P (fun i hi => Or.inr (hp i hi).1),
      proj_family_zero s t x y Q (fun i hi => Or.inl (hq i hi).1),
      proj_family_zero s t x y R (fun i hi => Or.inl (hr i hi).1)]
    simp only [bot_sup_eq, proj_family]
    exact iSup_subtype_eq_sup M J
  have hSupp : J.sup M ≤ Component.supported (J.sup L) (J.sup Rr) := by
    apply Finset.sup_le
    intro p hp z hz
    have h := Component.spanOn_supported s t p hz
    exact ⟨fun j => (Finset.le_sup (f := L) hp) (h.1 j),
      fun i => (Finset.le_sup (f := Rr) hp) (h.2 i)⟩
  have hLeft : J.sup L = ⊤ := req.left _ (by
    intro z hz j
    rw [hPU] at hz
    exact (hSupp hz).1 j)
  have hRight : J.sup Rr = ⊤ := req.right _ (by
    intro z hz i
    rw [hPU] at hz
    exact (hSupp hz).2 i)
  have hpos (p : ↥J) : 0 < finrank F (L p) ∧ 0 < finrank F (Rr p) ∧ 0 < finrank F (M p) := by
    obtain ⟨i,hi⟩ := (hmixed p p.2).1
    have h := (hmixed p p.2).2 i hi
    exact ⟨spanOn_pos s p hi h.1, spanOn_pos t p hi h.2,
      spanOn_pos z p hi (rankOne_ne_zero h.1 h.2)⟩
  have hA : 6 ≤ ∑ p : ↥J, finrank F (L p) := by
    have hd := dim_iSup_le (fun p : ↥J => L p)
    rw [iSup_subtype_eq_sup L J, hLeft, finrank_top, Module.finrank_fintype_fun_eq_card] at hd
    exact hd
  have hB : 6 ≤ ∑ p : ↥J, finrank F (Rr p) := by
    have hd := dim_iSup_le (fun p : ↥J => Rr p)
    rw [iSup_subtype_eq_sup Rr J, hRight, finrank_top, Module.finrank_fintype_fun_eq_card] at hd
    exact hd
  have hb : (∑ p : ↥J, finrank F (M p)) = finrank F (proj (fullFamily s t x y)) := by
    rw [Finset.sum_coe_sort J (fun p => finrank F (M p)), hPU]
    exact (Component.finrank_sup_eq_sum hind).symm
  have hK : 6 ≤ finrank F (proj (fullFamily s t x y)) := by
    rw [← hb]
    apply hA.trans
    apply Finset.sum_le_sum
    intro p _
    have hcap := hshape p p.2
    change finrank F (L p) + finrank F (Rr p) ≤ finrank F (M p) + 1 at hcap
    have hr := (hpos p).2.1
    omega
  have hproj (p : Finset I) : proj (family s t x y p) = M p := proj_family s t x y p
  refine ⟨⟨P,Q,R,J,hp,hq,hr,hmixed,hcover,?_,?_,?_,?_,hA,hB,hK⟩⟩
  · simpa only [hproj] using hind
  · intro p
    rw [hproj]
    exact hpos p
  · intro p
    rw [hproj]
    exact hshape p p.2
  · rw [← hb]
    apply Finset.sum_congr rfl
    intro p _
    rw [hproj]

noncomputable def grouping [Fintype I] [DecidableEq I]
    (s t : I → E F) (x y : I → V F) (req : Required (fullFamily s t x y)) :
    Grouping s t x y := Classical.choice (exists_grouping s t x y req)

end W4Review
