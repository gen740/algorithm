module
public import Proofs.Forest
@[expose] public section
namespace Archive.FourBound
open Finset Archive.Substitution Archive.Forest
set_option maxHeartbeats 4000000

def S : Finset ℕ := {1,2,4,8}
def D : Finset ℕ := {3,5,6,9,10,12}
def M : Finset ℕ := {3,5,6,7,9,10,11,12,13,14}
def H : Finset ℕ := insert 15 M
def L : Finset ℕ := insert 0 S
def hit (i j k : ℕ) := i+j = k ∧ i &&& j = 0
def pair (i : ℕ) := (i &&& (16-i), i-(i &&& (16-i)))

-- Coordinates 0..15 are subsets. The proof only needs support, so the
-- same lower bound works even with nonzero weights on all legal products.
theorem lower {T K : Type} [Field K] (s : Finset T) (a b c : Forms T K)
    (h : ∀ i j k, i < 16 → j < 16 → k < 16 →
        (coeff s a b c i j k ≠ 0 ↔ hit i j k)) : 33 ≤ s.card := by
  have lo : ∀ i ∈ L, i < 16 := by decide +kernel
  have hi : ∀ i ∈ H, i < 16 := by decide +kernel
  have si : S ⊆ L := by decide +kernel
  have dm : D ⊆ M := by decide +kernel
  have mh : M ⊆ H := by decide +kernel
  have left (i) (hi' : i ∈ H) (j) (hj : j ∈ H) :
      coeff s a b c i 0 j ≠ 0 ↔ i = j := by
    rw [h _ _ _ (hi _ hi') (by decide) (hi _ hj)]
    simp [hit]
  have keep (i j k : ℕ) (hi' : i ∈ H)
      (hk : (j ∈ H ∧ k ∈ M ∪ L) ∨ (j = 15 ∧ k = 15) ∨
        (j ∈ S ∧ k ∈ D) ∨ (j ∈ L ∧ k ∈ L)) :
      coeff s a b c i j k = 0 := by
    have z : j < 16 ∧ k < 16 ∧ ¬hit i j k := by
      rcases hk with ⟨u,v⟩|⟨rfl,rfl⟩|⟨u,v⟩|⟨u,v⟩
      · exact ⟨hi j u, (show ∀ x ∈ M ∪ L, x < 16 by decide +kernel) k v, (show ∀ x ∈ H, ∀ y ∈ H, ∀ z ∈ M ∪ L, ¬hit x y z
          by unfold hit; decide +kernel) i hi' j u k v⟩
      · exact ⟨by decide,by decide,(show ∀ x ∈ H, ¬hit x 15 15 by unfold hit; decide +kernel) i hi'⟩
      · exact ⟨lo j (si u), hi k (mh (dm v)), (show ∀ x ∈ H, ∀ y ∈ S, ∀ z ∈ D, ¬hit x y z
          by unfold hit; decide +kernel) i hi' j u k v⟩
      · exact ⟨lo j u, lo k v, (show ∀ x ∈ H, ∀ y ∈ L, ∀ z ∈ L, ¬hit x y z
          by unfold hit; decide +kernel) i hi' j u k v⟩
    exact not_ne_iff.mp (fun g => z.2.2 ((h _ _ _ (hi _ hi') z.1 z.2.1).mp g))
  obtain ⟨s₁,a₁,n₁,f⟩ := pay H (fun j => (0,j)) (fun j k => (j ∈ H ∧ k ∈ M ∪ L) ∨ (j = 15 ∧ k = 15) ∨ (j ∈ S ∧ k ∈ D) ∨ (j ∈ L ∧ k ∈ L)) left (fun i t j k => keep i j k t)
  have top : coeff s₁ b a₁ c 15 0 15 ≠ 0 := by
    rw [swap,f _ _ _ (.inr (.inl ⟨rfl,rfl⟩)),h _ _ _ (by decide) (by decide) (by decide)]
    unfold hit; decide +kernel
  let P := fun i k => (i ∈ S ∧ k ∈ D) ∨ (i ∈ L ∧ k ∈ L)
  have kR (i j k) (t : j ∈ H) (u : P i k) : coeff s a b c i j k = 0 := by
    have z := keep j i k t (.inr (.inr u))
    have sm : i < 16 ∧ k < 16 := by
      rcases u with ⟨x,y⟩|⟨x,y⟩
      · exact ⟨lo _ (si x),hi _ (mh (dm y))⟩
      · exact ⟨lo _ x,lo _ y⟩
    apply not_ne_iff.mp
    rw [h _ _ _ sm.1 (hi _ t) sm.2,show hit i j k = hit j i k by unfold hit; rw [Nat.add_comm,Nat.and_comm],
        ← h _ _ _ (hi _ t) sm.1 sm.2]
    simp [z]
  have z15 (i j : ℕ) (u : (i = 0 ∧ j ∈ M) ∨ (i ∈ S ∧ j ∈ D) ∨ (i ∈ L ∧ j ∈ L)) :
      coeff s₁ b a₁ c 15 i j = 0 := by
    have v : (i ∈ L ∧ j ∈ M) ∨ (i ∈ L ∧ j ∈ L) := by
      rcases u with ⟨rfl,hj⟩|⟨x,y⟩|w
      · exact .inl ⟨by decide,hj⟩
      · exact .inl ⟨si x,dm y⟩
      · exact .inr w
    have g : 15 ∈ H := by decide
    rw [swap,f _ _ _ (by
      rcases v with ⟨_,hj⟩|⟨_,hj⟩
      · exact .inl ⟨g,mem_union_left _ hj⟩
      · exact .inl ⟨g,mem_union_right _ hj⟩)]
    rcases v with ⟨u',v'⟩|⟨u',v'⟩
    · exact not_ne_iff.mp fun y => by
        have t := ((h _ _ _ (lo i u') (by decide) (hi j (mh v'))).mp y).1
        have := (show ∀ x ∈ M, x < 15 by decide +kernel) j v'
        omega
    · exact kR _ _ _ g (.inr ⟨u',v'⟩)
  obtain ⟨s₂,b₂,n₂,g⟩ := pay (s:=s₁) (a:=b) (b:=a₁) (c:=c) {15} (fun _ => (0,15))
    (fun i j => (i = 0 ∧ j ∈ M) ∨ (i ∈ S ∧ j ∈ D) ∨ (i ∈ L ∧ j ∈ L))
    (by simpa using top) (by simpa using z15)
  obtain ⟨s₃,b₃,n₃,q⟩ := pay (s:=s₂) (a:=b₂) (b:=a₁) (c:=c) M (fun j => (0,j)) P
    (by
      intro i u j v
      rw [g _ _ _ (.inl ⟨rfl,v⟩),swap,f _ _ _ (.inl ⟨mh u,mem_union_left _ v⟩),
        h _ _ _ (by decide) (hi _ (mh u)) (hi _ (mh v))]
      simp [hit])
    (by
      intro i u j k hk
      have w : k ∈ M ∪ L := hk.elim (fun x => mem_union_left _ (dm x.2))
        (fun x => mem_union_right _ x.2)
      rw [g _ _ _ (.inr hk),swap,f _ _ _ (.inl ⟨mh u,w⟩)]
      exact kR _ _ _ (mh u) hk)
  have clean (i j k) (u : P i k) (v : P j k) :
      coeff s₃ c a₁ b₃ k i j = coeff s a b c i j k := by
    rw [rotate,swap,q _ _ _ u,g _ _ _ (.inr u),swap,f _ _ _ (.inr (.inr v))]
  obtain ⟨s₄,c₄,n₄,r⟩ := pay (s:=s₃) (a:=c) (b:=a₁) (c:=b₃) L (fun j => (0,j))
    (fun i j => i ∈ S ∧ j ∈ S)
    (by
      intro i u j v
      dsimp only
      rw [clean _ _ _ (.inr ⟨by decide,u⟩) (.inr ⟨v,u⟩),
        h _ _ _ (by decide) (lo _ v) (lo _ u)]
      simp [hit,eq_comm])
    (by
      intro i u j k w
      rw [clean _ _ _ (.inr ⟨si w.1,u⟩) (.inr ⟨si w.2,u⟩)]
      apply not_ne_iff.mp
      rw [h _ _ _ (lo _ (si w.1)) (lo _ (si w.2)) (lo _ u)]
      exact (show ∀ x ∈ S, ∀ y ∈ S, ∀ z ∈ L, ¬hit x y z by unfold hit; decide +kernel)
        j w.1 k w.2 i u)
  obtain ⟨s₅,_,n₅,_⟩ := pay (s:=s₄) (a:=c₄) (b:=a₁) (c:=b₃) D pair (fun _ _ => False)
    (by
      intro i u j v
      have w := (show ∀ x ∈ D, (pair x).1 ∈ S ∧ (pair x).2 ∈ S by decide +kernel) j v
      rw [r _ _ _ w,clean _ _ _ (.inl ⟨w.1,u⟩) (.inl ⟨w.2,u⟩),
        h _ _ _ (lo _ (si w.1)) (lo _ (si w.2)) (hi _ (mh (dm u)))]
      exact (show ∀ x ∈ D, ∀ y ∈ D, hit (pair y).1 (pair y).2 x ↔ x = y by
        unfold hit; decide +kernel) i u j v)
    (by simp)
  rw [show H.card = 11 by decide] at n₁
  rw [card_singleton] at n₂
  rw [show M.card = 10 by decide] at n₃
  rw [show L.card = 5 by decide] at n₄
  rw [show D.card = 6 by decide] at n₅
  omega
end Archive.FourBound
