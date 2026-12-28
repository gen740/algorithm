import Proofs.GroupedFour.Bounds
import Proofs.GroupedFour.GroupDims
import Proofs.GroupedFour.Finish
import Proofs.GroupedFour.Pure
import Proofs.GroupedFour.Slices

namespace W4Review
open Module Submodule Component
variable {F I : Type} [Field F]

set_option maxHeartbeats 2000000

theorem block_lower [Fintype I] (s t : I → E F) (x y : I → V F)
    (req : Required (fullFamily s t x y)) : 21 ≤ Fintype.card I := by
  classical
  by_contra! hsmall
  let g := grouping s t x y req
  let U := fullFamily s t x y
  let K := proj (rest U)
  let k := finrank F (proj U)
  let e := finrank F K - 4
  have hU : finrank F U ≤ Fintype.card I :=
    finrank_range_le_card (R := F) (fun i => block (s i) (t i) (x i) (y i))
  have hD : LinearMap.range (diagCross (F := F)) ≤ K := req.mixed
  have h4 := finrank_mono hD
  rw [diag_dim] at h4
  have h6 : 6 ≤ finrank F (rest (rest U)) := (hollow_dim (F := F)).symm.le.trans (finrank_mono req.bottom)
  have hdim : k + finrank F K + finrank F (rest (rest U)) = finrank F U := by
    rw [add_assoc, show finrank F K + finrank F (rest (rest U)) = _ from dim_split (rest U)]
    exact dim_split U
  have he : finrank F K = 4 + e := by unfold e; omega
  have hke : k + e ≤ 10 := by omega
  have hk : 6 ≤ k := g.rank_ge
  let T := family s t x y
  let W := fun p : ↥g.J => proj (rest (T p))
  let P := proj (rest (T g.P))
  let Q := proj (rest (T g.Q))
  have p0 : proj (T g.P) = ⊥ :=
    proj_family_zero _ _ _ _ _ fun i hi => .inr (g.p_spec i hi).1
  have q0 : proj (T g.Q) = ⊥ :=
    proj_family_zero _ _ _ _ _ fun i hi => .inl (g.q_spec i hi).1
  have r0 : proj (T g.R) = ⊥ :=
    proj_family_zero _ _ _ _ _ fun i hi => .inl (g.r_spec i hi).1
  have r1 : proj (rest (T g.R)) = ⊥ :=
    (zero_wing (fun i : ↥g.R => s i) (fun i => t i) (fun i => x i) (fun i => y i)
      _ rfl (fun i => (g.r_spec i i.property).1) (fun i => (g.r_spec i i.property).2)).1
  have hrest : rest U = rest (T g.P) ⊔ rest (T g.Q) ⊔ rest (T g.R) ⊔
      ⨆ p : ↥g.J, rest (T p) := by
    rw [show U = _ from g.cover]
    apply split_four (T g.P) (T g.Q) (T g.R) (fun p : ↥g.J => T p)
    rw [p0, q0, r0]
    simp only [finrank_bot, zero_add]
    exact (congrArg (fun A : Submodule F (Block F) => finrank F (proj A)) g.cover).symm.trans
      g.rank_sum.symm
  have hK : K = P ⊔ Q ⊔ ⨆ p, W p := by
    unfold K
    rw [hrest]
    simp only [proj, Submodule.map_sup, Submodule.map_iSup] at r1 ⊢
    rw [r1, sup_bot_eq]
    rfl
  have hp : P ≤ K := by rw [hK]; exact le_sup_left.trans le_sup_left
  have hq : Q ≤ K := by rw [hK]; exact le_sup_right.trans le_sup_left
  have hw (p : ↥g.J) : W p ≤ K := by rw [hK]; exact (le_iSup W p).trans le_sup_right
  let f := LinearMap.fst F (M F) (M F)
  let l := LinearMap.snd F (M F) (M F)
  have hp0 : P ≤ rows f ⊥ := by
    apply rows_group s t x y g.P
    intro i hi j
    change (fun k => x i j * t i k) ∈ (⊥ : Submodule F (E F))
    simp [(g.p_spec i hi).1]
    rfl
  have hq0 : Q ≤ rows l ⊥ := by
    apply rows_group s t x y g.Q
    intro i hi j
    change (fun k => y i j * s i k) ∈ (⊥ : Submodule F (E F))
    simp [(g.q_spec i hi).1]
    rfl
  have hL (p : ↥g.J) : W p ≤ rows l (spanOn F s p) := by
    apply rows_group s t x y p
    intro i hi j
    exact (spanOn F s p).smul_mem (y i j) (mem_spanOn hi)
  have hR (p : ↥g.J) : W p ≤ rows f (spanOn F t p) := by
    apply rows_group s t x y p
    intro i hi j
    exact (spanOn F t p).smul_mem (x i j) (mem_spanOn hi)
  have hp' : finrank F P ≤ e := by
    simpa [W4Hand.capacity] using cut_bound hD he hp f (fun _ => rfl) ⊥ hp0
  have hq' : finrank F Q ≤ e := by
    simpa [W4Hand.capacity] using cut_bound hD he hq l (fun _ => rfl) ⊥ hq0
  have hn := no_pure s t x y g.P g.Q (fun i hi => (g.p_spec i hi).1)
    (fun i hi => (g.q_spec i hi).1) K hD (by omega) hp hq
  obtain ⟨units, sat, dp, dq, dw, ds⟩ := group_dimensions W P Q
    (fun p => finrank F (spanOn F s p)) (fun p => finrank F (spanOn F t p))
    (fun p => finrank F (proj (T p))) k e hk hke g.shape_pos g.shape g.rank_sum
    g.left_total g.right_total (by rw [← hK]; exact he) hp' hq'
    (subset_bound hD he hq l (fun _ => rfl) hq0 W (fun p => spanOn F s p) hw hL)
    (subset_bound hD he hp f (fun _ => rfl) hp0 W (fun p => spanOn F t p) hw hR) hn
  have hh : LinearMap.range (hollowLinear (F := F)) = rest (rest U) := by
    apply eq_of_le_of_finrank_eq req.bottom
    rw [hollow_dim]
    change 6 = finrank F (rest (rest U))
    omega
  rw [← hK] at ds
  have hz := finish g hrest hh.symm.le (fun p => (units p).1) dp dq dw ds
  change rest (rest U) = ⊥ at hz
  rw [hz, finrank_bot] at h6
  omega

/-- Every ordinary three-factor decomposition of the grouped fourth power
of W over a field has at least 36 summands. -/
theorem grouped_four_lower {r : ℕ} (a b c : Fin r → Mask → F)
    (h : ∀ i j k, ∑ t, a t i * b t j * c t k = if partition i j k then 1 else 0) :
    36 ≤ r := by
  obtain ⟨s,a',b',c',hc,hm⟩ := eliminate (s := Finset.univ) (a := a) (b := b) (c := c)
    (fun i j k _ _ _ _ => h i j k)
  obtain ⟨l,t,x,y,req⟩ := slices hm
  have hl := block_lower l t x y req
  rw [Fintype.card_coe] at hl
  simp only [Finset.card_univ, Fintype.card_fin] at hc
  omega

end W4Review
