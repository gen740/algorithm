import Proofs.GroupedFour.Split

namespace W4Review
open Module Submodule W4Hand Component
noncomputable section
variable {F I J : Type} [Field F]

theorem diag_inj : Function.Injective (diagCross (F := F)) :=
  fun _ _ h => crossLinear_injective (congrArg Prod.fst h)

theorem diag_dim : finrank F (LinearMap.range (diagCross (F := F))) = 4 := by
  rw [LinearMap.finrank_range_of_inj diag_inj]
  simp [V, Vertex]

theorem hollow_dim : finrank F (LinearMap.range (hollowLinear (F := F))) = 6 := by
  rw [LinearMap.finrank_range_of_inj hollowLinear_injective]
  simp [Edge]

theorem cap_mono : Monotone capacity := by
  intro r s hrs
  unfold capacity
  split_ifs <;> omega

def rows (f : Pair F →ₗ[F] M F) (S : Submodule F (E F)) : Submodule F (Pair F) where
  carrier := {z | ∀ i, f z i ∈ S}
  zero_mem' := by intro i; rw [map_zero]; exact S.zero_mem
  add_mem' := by intro a b ha hb i; rw [map_add]; exact S.add_mem (ha i) (hb i)
  smul_mem' := by intro a b hb i; rw [map_smul]; exact S.smul_mem a (hb i)

theorem cut_bound {K W : Submodule F (Pair F)} {e : ℕ}
    (hD : LinearMap.range (diagCross (F := F)) ≤ K)
    (hk : finrank F K = 4 + e) (hw : W ≤ K)
    (f : Pair F →ₗ[F] M F) (hf : ∀ z, f (diagCross z) = crossLinear z)
    (S : Submodule F (E F)) (hs : W ≤ rows f S) :
    finrank F W ≤ e + capacity (finrank F S) := by
  let D := LinearMap.range (diagCross (F := F))
  have hcap := capacity_bound (W.comap diagCross) S (by
    intro z hz i
    have h : f (diagCross z) i ∈ S := hs (mem_comap.mp hz) i
    rw [hf] at h
    exact h)
  rw [← dim_map_inj diag_inj, map_comap_eq] at hcap
  have h := finrank_sup_add_finrank_inf_eq D W
  have hd : finrank F D = 4 := diag_dim
  have hle := finrank_mono (sup_le hD hw)
  apply le_trans _ (Nat.add_le_add_left hcap e)
  unfold D at *
  omega

theorem dim_sup_bound {A : Type} [AddCommGroup A] [Module F A] [FiniteDimensional F A]
    (S : J → Submodule F A) (u : Finset J) :
    finrank F (u.sup S : Submodule F A) ≤ ∑ j ∈ u, finrank F (S j) := by
  classical
  induction u using Finset.induction_on with
  | empty => simp
  | @insert i u hi ih =>
    rw [Finset.sup_insert, Finset.sum_insert hi]
    have := finrank_sup_add_finrank_inf_eq (S i) (u.sup S)
    omega

theorem subset_bound {K Q : Submodule F (Pair F)} {e : ℕ}
    (hD : LinearMap.range (diagCross (F := F)) ≤ K)
    (hk : finrank F K = 4 + e) (hq : Q ≤ K)
    (f : Pair F →ₗ[F] M F) (hf : ∀ z, f (diagCross z) = crossLinear z)
    (hzero : Q ≤ rows f ⊥)
    (W : J → Submodule F (Pair F)) (S : J → Submodule F (E F))
    (hw : ∀ j, W j ≤ K) (hs : ∀ j, W j ≤ rows f (S j)) (u : Finset J) :
    finrank F (Q ⊔ u.sup W : Submodule F (Pair F)) ≤
      e + capacity (∑ j ∈ u, finrank F (S j)) := by
  apply le_trans _ (Nat.add_le_add_left (cap_mono (dim_sup_bound S u)) e)
  apply cut_bound hD hk (sup_le hq (Finset.sup_le fun j _ => hw j)) f hf
  apply sup_le
  · intro z hz i
    exact (bot_le : (⊥ : Submodule F (E F)) ≤ u.sup S) (hzero hz i)
  · apply Finset.sup_le
    intro j hj z hz i
    exact (Finset.le_sup (f := S) hj) (hs j hz i)

theorem rows_group (s t : I → E F) (x y : I → V F) (p : Finset I)
    (f : Pair F →ₗ[F] M F) (S : Submodule F (E F))
    (h : ∀ i ∈ p, ∀ j, f (block (s i) (t i) (x i) (y i)).2.1 j ∈ S) :
    proj (rest (span F (Set.range fun i : ↥p => block (s i) (t i) (x i) (y i)))) ≤ rows f S := by
  let g := (LinearMap.fst F (Pair F) (H F)).comp (LinearMap.snd F (Z F) (Pair F × H F))
  have hle : span F (Set.range fun i : ↥p => block (s i) (t i) (x i) (y i)) ≤
      (rows f S).comap g := by
    apply span_le.mpr
    rintro _ ⟨i,rfl⟩
    exact h i i.property
  intro z hz
  obtain ⟨y,hy⟩ := mem_proj.mp hz
  exact hle (mem_rest.mp hy)
end
end W4Review
