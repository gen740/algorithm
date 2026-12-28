module
public import Proofs.Jet

@[expose] public section
namespace Archive.JetLower
open Finset Archive.Jet
variable {d : ℕ} {K T : Type} [Field K] {s : Finset T} {a b c : Forms d T K}
  {L R : Finset (Edge d)}

-- Elimination may change the constant row and column of mixed slices.
-- The proof below never uses these coefficients after elimination.
structure Core (s : Finset T) (a b c : Forms d T K) : Prop where
  left : ∀ i k, coef s a b c z (low i) (low k) = δ i k
  right : ∀ i k, coef s a b c (low i) z (low k) = δ i k
  diag : ∀ i k, coef s a b c (v i) (v i) k = 0
  edge : ∀ (e : Edge d) k, coef s a b c (v e.val.1) (v e.val.2) k = δ (m e) k
  rev : ∀ (e : Edge d) k, coef s a b c (v e.val.2) (v e.val.1) k = δ (m e) k

def Rows (L : Finset (Edge d)) (s : Finset T) (a b c : Forms d T K) : Prop :=
  (∀ e ∈ L, ∀ y k, coef s a b c (m e) y (low k) = 0) ∧
  (∀ e ∈ L, ∀ y, y ≠ z → ∀ k, coef s a b c (m e) y k = 0) ∧
  (∀ e ∈ L, ∀ f ∈ L, coef s a b c (m e) z (m f) = δ e f)

lemma swap (s : Finset T) (a b c : Forms d T K) (x y k : Slot d) :
    coef s a b c x y k = coef s b a c y x k := by
  unfold coef
  apply sum_congr rfl
  intro t _
  rw [mul_comm (a t x)]

lemma flipped (h : Core s a b c) : Core s b a c := by
  constructor <;> intros <;> rw [swap]
  · apply h.right
  · apply h.left
  · apply h.diag
  · apply h.rev
  · apply h.edge

lemma evalEdge (e : Edge d) (k : Slot d) :
    spec (K := K) L R (v e.val.1) (v e.val.2) k = δ (m e) k := by
  rcases k with (_|f)
  · rename_i j
    cases j <;> simp [spec, cross, δ, v, low, z, m]
  have h := e.property
  have g := f.property
  by_cases eq : e = f
  · subst f
    simp [spec,cross,δ,v,m,z,low,ne_of_lt h,ne_of_gt h]
  have neq : e.val.1 = f.val.1 → e.val.2 ≠ f.val.2 :=
    fun h₁ h₂ => eq (Subtype.ext (Prod.ext h₁ h₂))
  have no : e.val.1 = f.val.2 → e.val.2 ≠ f.val.1 := by omega
  simp [spec,cross,δ,v,m,z,low,eq]
  split_ifs <;> simp_all

lemma transpose (x y k : Slot d) :
    spec (K := K) L R x y k = spec R L y x k := by
  rcases k with (i|e)
  · cases i <;> simp only [spec,cross] <;> ring
  · simp only [spec,cross]
    split_ifs <;> ring

lemma initial (h : ∀ x y k, coef s a b c x y k = spec L R x y k) :
    Core s a b c := by
  constructor
  · intro i k; cases i <;> cases k <;> simp [h,spec,cross,δ,z,low,v]
  · intro i k; cases i <;> cases k <;> simp [h,spec,cross,δ,z,low,v]
  · intro i k
    rcases k with (j|e)
    · cases j <;> simp [h,spec,cross,δ,z,low,v]
    have ne := ne_of_lt e.property
    simp [h,spec,cross,δ,z,low,v,m]
    split_ifs <;> simp_all
  · intro e k; rw [h,evalEdge]
  · intro e k; rw [h,transpose,evalEdge]

lemma rows (h : ∀ x y k, coef s a b c x y k = spec L R x y k) : Rows L s a b c := by
  refine ⟨?_,?_,?_⟩
  · intro e _ y k; cases k <;> simp [h,spec,cross,δ,z,low,v,m]
  · intro e _ y ne k
    rcases k with (i|f)
    · cases i <;> simp [h,spec,cross,δ,z,low,v,m]
    simp [h,spec,cross,δ,ne,m,v,low,z] at *
  · intro e he f hf
    simp [h,spec,cross,δ,z,low,v,m,hf]


-- A combination of the remaining slices cannot be a rank-one matrix
-- having a nonzero entry on (0,i). This works for nonsymmetric programs.
lemma noOne (h : Core s a b c) (w u r : Slot d → K)
    (hu : ∀ x y, ∑ k, w k * coef s a b c x y k = u x * r y)
    (i : Fin d) (hi : r (v i) ≠ 0) : w = 0 := by
  have diag (j : Fin d) : u (v j) * r (v j) = 0 := by
    rw [← hu]; simp [h.diag]
  have zero (e : Edge d) : w (m e) = 0 := by
    have a₁ := hu (v e.val.1) (v e.val.2)
    have a₂ := hu (v e.val.2) (v e.val.1)
    simp [h.edge e, h.rev e, δ] at a₁ a₂
    rcases mul_eq_zero.mp (diag e.val.1) with h₁ | h₁
    · rwa [h₁, zero_mul] at a₁
    · rwa [h₁, mul_zero] at a₂
  have l (j : Option (Fin d)) : w (low j) = u z * r (low j) := by
    have e := hu z (low j)
    rw [Fintype.sum_sum_type] at e
    simpa [show ∀ e, w (.inr e) = 0 from zero,
      show ∀ k, coef s a b c z (low j) (.inl k) = δ j k from h.left j, δ, low] using e
  have g := hu (v i) z
  rw [Fintype.sum_sum_type] at g
  have ri : w (v i) = u (v i) * r z := by
    simpa [show ∀ e, w (.inr e) = 0 from zero,
      show ∀ k, coef s a b c (v i) z (.inl k) = δ (some i) k from h.right (some i),
      δ, v, low] using g
  have ui := (mul_eq_zero.mp (diag i)).resolve_right hi
  have uz : u z = 0 := by
    rw [ui,zero_mul] at ri
    exact (mul_eq_zero.mp ((l (some i)).symm.trans ri)).resolve_right hi
  funext k
  rcases k with (j|e)
  · exact (l j).trans (by rw [uz,zero_mul]; rfl)
  · exact zero e

theorem coreBound (hd : 0 < d) (h : Core s a b c) :
    2 + d + d.choose 2 ≤ s.card := by
  classical
  let i : Fin d := ⟨0,hd⟩
  have pivot : ∃ p ∈ s, b p (v i) ≠ 0 := by
    by_contra! none
    have w := h.left (some i) (some i)
    have empty : coef s a b c z (v i) (v i) = 0 :=
      sum_eq_zero fun t ht => by rw [none t ht,mul_zero,zero_mul]
    have bad : (0 : K) = 1 := empty.symm.trans (w.trans (ite_eq_left rfl))
    exact zero_ne_one bad
  obtain ⟨p,hp,hi⟩ := pivot
  let F : (Slot d → K) →ₗ[K] (↥(s.erase p) → K) :=
    { toFun := fun w t => ∑ k, w k * c t.val k
      map_add' := by intros; funext; simp [add_mul,sum_add_distrib]
      map_smul' := by intros; funext; simp only [Pi.smul_apply, RingHom.id_apply, smul_eq_mul, mul_sum, mul_assoc] }
  have inj : Function.Injective F := by
    rw [injective_iff_map_eq_zero]
    intro w hw
    apply noOne h w (fun x => a p x * ∑ k, w k * c p k) (b p) _ i hi
    intro x y
    simp only [coef,mul_sum]
    rw [sum_comm, sum_eq_single_of_mem p hp]
    · simp only [sum_mul]
      apply sum_congr rfl
      intros; ring
    · intro t ht ne
      have e : ∑ k, w k * c t k = 0 := congrFun hw ⟨t,mem_erase.mpr ⟨ne,ht⟩⟩
      simp only [mul_left_comm (w _) (a t x * b t y), ← mul_sum, e, mul_zero]
  have n := LinearMap.finrank_le_finrank_of_injective inj
  rw [Module.finrank_pi, Module.finrank_pi, Fintype.card_coe, card_erase_of_mem hp] at n
  simp only [Slot,Fintype.card_sum,Fintype.card_option,Fintype.card_fin,edgeCard] at n
  omega


def cancel (a : Forms d T K) (p : T) (e : Edge d) : Forms d T K :=
  fun t x => a t x - a p x / a p (m e) * a t (m e)

lemma elim [DecidableEq T] (e : Edge d) (p : T) (hp : p ∈ s) (hn : a p (m e) ≠ 0)
    (x y k : Slot d) :
    coef (s.erase p) (cancel a p e) b c x y k = coef s a b c x y k -
      a p x / a p (m e) * coef s a b c (m e) y k := by
  unfold coef
  let f := fun t => cancel a p e t x * b t y * c t k
  have hz : f p = 0 := by simp [f,cancel,hn]
  have total := add_sum_erase s f hp
  rw [hz,zero_add] at total
  rw [total,mul_sum,← sum_sub_distrib]
  apply sum_congr rfl
  intro t _
  dsimp [f,cancel]
  ring

-- Cancel one product per independent mixed input on the left. All other
-- left pivots and all right pivots survive, including those on the same pair.
lemma peel (h : Core s a b c) (ha : Rows L s a b c) (hb : Rows R s b a c) :
    ∃ s' : Finset T, ∃ a', Core s' a' b c ∧ Rows R s' b a' c ∧ s'.card + L.card = s.card := by
  classical
  induction L using Finset.induction_on generalizing a s with
  | empty => exact ⟨s,a,h,hb,by simp⟩
  | @insert e L he ih =>
    have he' := mem_insert_self e L
    have pivot : ∃ p ∈ s, a p (m e) ≠ 0 := by
      by_contra! bad
      have u : coef s a b c (m e) z (m e) = 0 :=
        sum_eq_zero fun t ht => by rw [bad t ht,zero_mul,zero_mul]
      rw [ha.2.2 e he' e he'] at u
      simp [δ] at u
    obtain ⟨p,hp,hn⟩ := pivot
    have keep (x y k : Slot d) (hy : y ≠ z) :
        coef (s.erase p) (cancel a p e) b c x y k = coef s a b c x y k := by
      rw [elim e p hp hn,ha.2.1 e he' y hy,mul_zero,sub_zero]
    have base (x y : Slot d) (k : Option (Fin d)) :
        coef (s.erase p) (cancel a p e) b c x y (low k) = coef s a b c x y (low k) := by
      rw [elim e p hp hn,ha.1 e he',mul_zero,sub_zero]
    have core : Core (s.erase p) (cancel a p e) b c := by
      constructor
      · intros; rw [base,h.left]
      · intros; rw [base,h.right]
      · intros; rw [keep _ _ _ (by simp [v,z,low]),h.diag]
      · intro f k; rw [keep _ _ _ (by simp [v,z,low]),h.edge f]
      · intro f k; rw [keep _ _ _ (by simp [v,z,low]),h.rev f]
    have l : Rows L (s.erase p) (cancel a p e) b c := by
      refine ⟨?_,?_,?_⟩
      · intro f hf y k; rw [base,ha.1 f (mem_insert_of_mem hf)]
      · intro f hf y hy k; rw [keep _ _ _ hy,ha.2.1 f (mem_insert_of_mem hf) y hy]
      · intro f hf g hg
        have ne : e ≠ g := by rintro rfl; contradiction
        rw [elim e p hp hn,ha.2.2 e he' g (mem_insert_of_mem hg),
          ha.2.2 f (mem_insert_of_mem hf) g (mem_insert_of_mem hg)]
        simp [δ,ne]
    have r : Rows R (s.erase p) b (cancel a p e) c := by
      have aux (f : Edge d) (x k : Slot d) :
          coef (s.erase p) b (cancel a p e) c (m f) x k = coef s b a c (m f) x k := by
        rw [swap,keep _ _ _ (by simp [m,z,low]),swap]
      unfold Rows at hb ⊢
      simpa only [aux] using hb
    obtain ⟨s',a',ch,cr,sz⟩ := ih core l r
    refine ⟨s',a',ch,cr,?_⟩
    rw [card_insert_of_notMem he,← Nat.add_assoc,sz,card_erase_add_one hp]

theorem bound (hd : 0 < d) {r : ℕ} (plan : Plan K L R r) :
    2 + d + d.choose 2 + L.card + R.card ≤ r := by
  obtain ⟨T,inst,a,b,c,rfl,h⟩ := plan
  have hb : Rows R univ b a c := rows (by intros; rw [swap,h,transpose])
  obtain ⟨s',a',ch,cr,sz⟩ := peel (initial h) (rows h) hb
  obtain ⟨s'',_,ch',_,sz'⟩ := peel (flipped ch) cr (R := ∅) (by simp [Rows])
  have n := coreBound hd ch'
  rw [card_univ] at sz
  omega

end Archive.JetLower
