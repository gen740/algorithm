module
public import Proofs.Substitution
@[expose] public section
namespace Archive.Forest
open Finset Archive.Substitution
variable {T K : Type} [Field K]
variable {s : Finset T} {a b c : Forms T K}

-- Simultaneously pivot on rows indexed by I. The entries whose (column,output)
-- satisfy P are guaranteed not to change. No promises about other entries.
lemma pay (I : Finset ℕ) (w : ℕ → ℕ × ℕ) (P : ℕ → ℕ → Prop)
    (diag : ∀ i ∈ I, ∀ j ∈ I, coeff s a b c i (w j).1 (w j).2 ≠ 0 ↔ i = j)
    (van : ∀ i ∈ I, ∀ j k, P j k → coeff s a b c i j k = 0) :
    ∃ (u : Finset T) (a' : Forms T K), u.card + I.card = s.card ∧
      ∀ i j k, P j k → coeff u a' b c i j k = coeff s a b c i j k := by
  classical
  induction I using Finset.induction_on generalizing s a with
  | empty => exact ⟨s,a,by simp,by intros; rfl⟩
  | @insert x I hx ih =>
    have mx := mem_insert_self x I
    obtain ⟨p,hp,h⟩ := pivot _ _ _ _ _ _ _ ((diag x mx x mx).mpr rfl)
    have eq := eliminate s a b c p x hp h
    have unchanged (i j k) (z : coeff s a b c x j k = 0) :
        coeff (s.erase p) (cancel a p x) b c i j k = coeff s a b c i j k := by
      rw [eq,z,mul_zero,sub_zero]
    obtain ⟨u,d,n,g⟩ := ih (s := s.erase p) (a := cancel a p x)
      (by
        intro i hi j hj
        have mj : j ∈ insert x I := mem_insert_of_mem hj
        rw [unchanged _ _ _ (not_ne_iff.mp (fun v => hx (((diag x mx j mj).mp v).symm ▸ hj)))]
        exact diag i (mem_insert_of_mem hi) j mj)
      (by
        intro i hi j k hP
        rw [unchanged _ _ _ (van _ mx j k hP),van i (mem_insert_of_mem hi) j k hP])
    rw [card_erase_of_mem hp] at n
    refine ⟨u,d,?_,fun i j k t => (g i j k t).trans (unchanged i j k (van _ mx j k t))⟩
    have := card_pos.mpr (show s.Nonempty from ⟨p,hp⟩)
    rw [card_insert_of_notMem hx]
    omega

lemma rotate (s : Finset T) (a b c : Forms T K) (i j k : ℕ) :
    coeff s c a b k i j = coeff s a b c i j k :=
  sum_congr rfl fun _ _ => by ring

-- Leaf order on edge labels. At each step x occurs only in edge e among
-- the remaining labels and that edge has two nonzero off-diagonal entries.
inductive Peel (f : ℕ → ℕ → ℕ → K) (V : Finset ℕ) : Finset ℕ → Prop where
  | empty : Peel f V ∅
  | step {E : Finset ℕ} {e x y : ℕ} (fresh : e ∉ E) (hx : x ∈ V) (hy : y ∈ V)
      (xy : f x y e ≠ 0) (yx : f y x e ≠ 0) (xx : f x x e = 0)
      (gone : ∀ j ∈ V, ∀ k ∈ E, f x j k = 0 ∧ f j x k = 0)
      (tail : Peel f V E) : Peel f V (insert e E)

lemma edgeBound {V E : Finset ℕ} {f : ℕ → ℕ → ℕ → K}
    (tree : Peel f V E)
    (eq : ∀ i ∈ V, ∀ j ∈ V, ∀ k ∈ E, coeff s a b c i j k = f i j k) :
    2*E.card ≤ s.card := by
  classical
  induction tree generalizing s a b with
  | empty => simp
  | @step E e x y fresh hx hy xy yx xx gone _ ih =>
    have me := mem_insert_self e E
    obtain ⟨p,hp,h⟩ := pivot _ _ _ _ _ _ _ (show coeff s a b c x y e ≠ 0 by
      rwa [eq x hx y hy e me])
    have left := eliminate s a b c p x hp h
    have t : coeff (s.erase p) b (cancel a p x) c x y e ≠ 0 := by
      rw [swap,left,eq y hy x hx e me,eq x hx x hx e me,xx,mul_zero,sub_zero]
      exact yx
    obtain ⟨q,hq,hb⟩ := pivot _ _ _ _ _ _ _ t
    have right := eliminate (s.erase p) b (cancel a p x) c q x hq hb
    have keep (i) (hi : i ∈ V) (j) (hj : j ∈ V) (k) (hk : k ∈ E) :
        coeff (s.erase p) b (cancel a p x) c j i k = f i j k := by
      rw [swap,left,eq i hi j hj k (mem_insert_of_mem hk),
        eq x hx j hj k (mem_insert_of_mem hk),(gone j hj k hk).1,mul_zero,sub_zero]
    have n := ih (s := (s.erase p).erase q) (a := cancel a p x) (b := cancel b q x) (by
      intro i hi j hj k hk
      rw [swap,right,keep i hi j hj k hk,keep i hi x hx k hk,(gone i hi k hk).2,
        mul_zero,sub_zero])
    have pos := card_pos.mpr (show (s.erase p).Nonempty from ⟨q,hq⟩)
    rw [card_erase_of_mem hq,card_erase_of_mem hp] at n
    rw [card_erase_of_mem hp] at pos
    rw [card_insert_of_notMem fresh]
    omega

-- V: directions, E: second outputs, Z: isolated directions, L/R: second inputs.
-- We combine L and Z into one set U. All constraints concern a finite box.
theorem lower (V E U R : Finset ℕ)
    (tree : Peel (coeff s a b c) V E)
    (left : ∀ i ∈ U, ∀ j ∈ U, coeff s a b c i 0 j ≠ 0 ↔ i = j)
    (lz : ∀ i ∈ U, ∀ j k, (j ∈ V ∪ R ∨ k = 0) → coeff s a b c i j k = 0)
    (right : ∀ i ∈ R, ∀ j ∈ R, coeff s a b c 0 i j ≠ 0 ↔ i = j)
    (rz : ∀ i ∈ R, ∀ j k, (j ∈ V ∨ k ∈ insert 0 V) → coeff s a b c j i k = 0)
    (value : coeff s a b c 0 0 0 ≠ 0)
    (lin : ∀ i ∈ V, ∀ j ∈ V, coeff s a b c 0 j i ≠ 0 ↔ i = j)
    (vzero : ∀ i ∈ insert 0 V, ∀ j ∈ V, coeff s a b c i j 0 = 0)
    (lzero : ∀ i ∈ V, ∀ j ∈ V, ∀ k ∈ V, coeff s a b c i j k = 0) :
    1 + V.card + 2*E.card + U.card + R.card ≤ s.card := by
  obtain ⟨s₁,a₁,n₁,g₁⟩ := pay (s:=s) (a:=a) (b:=b) (c:=c)
    U (fun j => (0,j)) (fun j k => j ∈ V ∪ R ∨ k = 0) left lz
  have preserve (i j k) (hj : j ∈ V ∪ R ∨ k = 0) :
      coeff s₁ b a₁ c j i k = coeff s a b c i j k := by rw [swap,g₁ i j k hj]
  obtain ⟨s₂,b₂,n₂,g₂⟩ := pay (s:=s₁) (a:=b) (b:=a₁) (c:=c)
    R (fun j => (0,j)) (fun j k => j ∈ V ∨ k ∈ insert 0 V)
    (by
      intro i hi j hj
      rw [preserve _ _ _ (.inl (mem_union_right _ hi))]
      exact right i hi j hj)
    (by
      intro i hi j k hk
      rw [preserve _ _ _ (.inl (mem_union_right _ hi))]
      exact rz i hi j k hk)
  have same (i j k) (h : j ∈ V ∪ R ∨ k = 0) (h' : i ∈ V ∨ k ∈ insert 0 V) :
      coeff s₂ c a₁ b₂ k i j = coeff s a b c i j k := by
    rw [rotate,swap,g₂ j i k h',preserve i j k h]
  obtain ⟨s₃,c₃,n₃,g₃⟩ := pay (s:=s₂) (a:=c) (b:=a₁) (c:=b₂)
    {0} (fun _ => (0,0)) (fun i j => i ∈ insert 0 V ∧ j ∈ V)
    (by
      intro i hi j hj
      simp only [mem_singleton] at hi hj
      subst i j
      rw [same _ _ _ (.inr rfl) (.inr (mem_insert_self _ _))]
      exact iff_of_true value rfl)
    (by
      intro i hi j k hk
      rw [mem_singleton.mp hi,same _ _ _ (.inl (mem_union_left _ hk.2)) (.inr (mem_insert_self _ _))]
      exact vzero j hk.1 k hk.2)
  have prev (k i j) (hi : i ∈ insert 0 V) (hj : j ∈ V)
      (hk : i ∈ V ∨ k ∈ insert 0 V) :
      coeff s₃ c₃ a₁ b₂ k i j = coeff s a b c i j k := by
    rw [g₃ k i j ⟨hi,hj⟩,same i j k (.inl (mem_union_left _ hj)) hk]
  obtain ⟨s₄,c₄,n₄,g₄⟩ := pay (s:=s₃) (a:=c₃) (b:=a₁) (c:=b₂)
    V (fun j => (0,j)) (fun i j => i ∈ V ∧ j ∈ V)
    (by
      intro i hi j hj
      rw [prev _ _ _ (mem_insert_self _ _) hj (.inr (mem_insert_of_mem hi))]
      exact lin i hi j hj)
    (by
      intro i hi j k hk
      rw [prev _ _ _ (mem_insert_of_mem hk.1) hk.2 (.inl hk.1)]
      exact lzero j hk.1 k hk.2 i hi)
  have last := edgeBound (s:=s₄) (a:=a₁) (b:=b₂) (c:=c₄) tree (by
    intro i hi j hj k _
    rw [← rotate,g₄ k i j ⟨hi,hj⟩,prev _ _ _ (mem_insert_of_mem hi) hj (.inl hi)])
  rw [card_singleton] at n₃
  omega

end Archive.Forest
