module
public import Mathlib.LinearAlgebra.Matrix.Rank
public import Mathlib.Tactic.Ring

@[expose] public section
namespace Archive.TopPeel
open Finset
variable {X Y O T K : Type} [Field K] [DecidableEq X] [DecidableEq Y] [DecidableEq O]

def δ {I : Type} [DecidableEq I] (x y : I) : K := if x = y then 1 else 0

-- Inactive extra slots are zero-padded. Restricting or extending forms by zero is free.
def spec (x₀ : X) (y₀ : Y) (f : X → Y → O) (L R : Finset O) :
    X ⊕ O → Y ⊕ O → O → K
  | .inl x, .inl y, k => δ (f x y) k
  | .inr e, .inl y, k => if e ∈ L then δ y y₀ * δ e k else 0
  | .inl x, .inr e, k => if e ∈ R then δ x x₀ * δ e k else 0
  | .inr _, .inr _, _ => 0

def coef {I J : Type} (s : Finset T) (a : T → I → K) (b : T → J → K) (c : T → O → K)
    (x : I) (y : J) (k : O) : K := ∑ t ∈ s, a t x * b t y * c t k

def Plan (K : Type) [Field K] (x₀ : X) (y₀ : Y) (f : X → Y → O)
    (L R : Finset O) (r : ℕ) : Prop :=
  ∃ (T : Type) (_ : Fintype T) (a : T → X ⊕ O → K) (b : T → Y ⊕ O → K) (c : T → O → K),
    Fintype.card T = r ∧ ∀ x y k, coef univ a b c x y k = spec x₀ y₀ f L R x y k

variable {x₀ : X} {y₀ : Y} {f : X → Y → O} {H L R : Finset O}
  {s : Finset T} {a : T → X ⊕ O → K} {b : T → Y ⊕ O → K} {c : T → O → K}

def Core (x₀ : X) (y₀ : Y) (f : X → Y → O) (H : Finset O)
    (s : Finset T) (a : T → X ⊕ O → K) (b : T → Y ⊕ O → K) (c : T → O → K) : Prop :=
  ∀ x y k, k ∉ H ∨ (x ≠ x₀ ∧ y ≠ y₀) → coef s a b c (.inl x) (.inl y) k = δ (f x y) k

def Rows (y₀ : Y) (H L : Finset O)
    (s : Finset T) (a : T → X ⊕ O → K) (b : T → Y ⊕ O → K) (c : T → O → K) : Prop :=
  (∀ e ∈ L, ∀ y k, k ∉ H ∨ y ≠ .inl y₀ → coef s a b c (.inr e) y k = 0) ∧
  (∀ e ∈ L, ∀ g ∈ L, coef s a b c (.inr e) (.inl y₀) g = δ e g)

omit [DecidableEq X] [DecidableEq Y] [DecidableEq O] in
lemma swap (x y k) : coef s a b c x y k = coef s b a c y x k := by
  exact sum_congr rfl fun _ _ => by rw [mul_comm (a _ _)]

omit [DecidableEq X] [DecidableEq Y] in
lemma flipped (h : Core x₀ y₀ f H s a b c) :
    Core y₀ x₀ (fun y x => f x y) H s b a c := by
  intro y x k hk
  rw [swap,h x y k (hk.imp_right And.symm)]

lemma initRows (eq : ∀ x y k, coef s a b c x y k = spec x₀ y₀ f L R x y k)
    (sub : L ⊆ H) : Rows y₀ H L s a b c := by
  constructor
  · intro e he y k hy
    rw [eq]
    cases y with
    | inl y =>
      rcases hy with hk|hy
      · have ne : e ≠ k := fun h => hk (h ▸ sub he)
        simp [spec,δ,ne]
      · simp [spec,δ,show y ≠ y₀ from fun h => hy (congrArg Sum.inl h)]
    | inr => rfl
  · intro e he g _
    rw [eq]
    simp [spec,δ,he]

def cancel (a : T → X ⊕ O → K) (p : T) (e : O) : T → X ⊕ O → K :=
  fun t x => a t x - a p x / a p (.inr e) * a t (.inr e)

omit [DecidableEq X] [DecidableEq Y] [DecidableEq O] in
lemma elim [DecidableEq T] (e : O) (p : T) (hp : p ∈ s) (hn : a p (.inr e) ≠ 0)
    (x y k) :
    coef (s.erase p) (cancel a p e) b c x y k = coef s a b c x y k -
      a p x / a p (.inr e) * coef s a b c (.inr e) y k := by
  unfold coef
  let g := fun t => cancel a p e t x * b t y * c t k
  have hz : g p = 0 := by simp [g,cancel,hn]
  have total := add_sum_erase s g hp
  rw [hz,zero_add] at total
  rw [total,mul_sum,← sum_sub_distrib]
  apply sum_congr rfl
  intro t _
  dsimp [g,cancel]
  ring

omit [DecidableEq X] [DecidableEq Y] in
lemma peel (h : Core x₀ y₀ f H s a b c) (ha : Rows y₀ H L s a b c)
    (hb : Rows x₀ H R s b a c) :
    ∃ s' : Finset T, ∃ a', Core x₀ y₀ f H s' a' b c ∧
      Rows x₀ H R s' b a' c ∧ s'.card + L.card = s.card := by
  classical
  induction L using Finset.induction_on generalizing a s with
  | empty => exact ⟨s,a,h,hb,by simp⟩
  | @insert e L he ih =>
    have he' := mem_insert_self e L
    have pivot : ∃ p ∈ s, a p (.inr e) ≠ 0 := by
      by_contra! bad
      have u : coef s a b c (.inr e) (.inl y₀) e = 0 :=
        sum_eq_zero fun t ht => by rw [bad t ht,zero_mul,zero_mul]
      rw [ha.2 e he' e he'] at u
      simp [δ] at u
    obtain ⟨p,hp,hn⟩ := pivot
    have keep (x y k) (hy : k ∉ H ∨ y ≠ Sum.inl y₀) :
        coef (s.erase p) (cancel a p e) b c x y k = coef s a b c x y k := by
      rw [elim e p hp hn,ha.1 e he' y k hy,mul_zero,sub_zero]
    have core : Core x₀ y₀ f H (s.erase p) (cancel a p e) b c := by
      intro x y k hk
      rw [keep _ _ _ (hk.imp_right fun h eq => h.2 (Sum.inl.inj eq)),h x y k hk]
    have l : Rows y₀ H L (s.erase p) (cancel a p e) b c := by
      constructor
      · intro g hg y k hy
        rw [keep _ _ _ hy,ha.1 g (mem_insert_of_mem hg) y k hy]
      · intro g hg j hj
        have ne : e ≠ j := fun eq => he (eq.symm ▸ hj)
        rw [elim e p hp hn,ha.2 e he' j (mem_insert_of_mem hj),
          ha.2 g (mem_insert_of_mem hg) j (mem_insert_of_mem hj)]
        simp [δ,ne]
    have r : Rows x₀ H R (s.erase p) b (cancel a p e) c := by
      have aux (g : O) (x : X ⊕ O) (k : O) :
          coef (s.erase p) b (cancel a p e) c (.inr g) x k = coef s b a c (.inr g) x k := by
        rw [swap,keep _ _ _ (.inr (by simp)),swap]
      unfold Rows at hb ⊢
      simpa only [aux] using hb
    obtain ⟨s',a',ch,cr,sz⟩ := ih core l r
    refine ⟨s',a',ch,cr,?_⟩
    rw [card_insert_of_notMem he,← Nat.add_assoc,sz,card_erase_add_one hp]


variable [Fintype O]

-- Each affected output needs one witness away from both constant axes.
def Witness (x₀ : X) (y₀ : Y) (f : X → Y → O) (H : Finset O) :=
  ∀ j, ∃ x y, f x y = j ∧ (j ∈ H → x ≠ x₀ ∧ y ≠ y₀)

omit [DecidableEq X] [DecidableEq Y] in
lemma independent (h : Core x₀ y₀ f H s a b c) (hit : Witness x₀ y₀ f H)
    (w : O → K) (hw : ∀ x y, ∑ k, w k * coef s a b c (.inl x) (.inl y) k = 0) :
    w = 0 := by
  have zero (j) (hj : j ∈ H) : w j = 0 := by
    obtain ⟨x,y,eq,avoid⟩ := hit j
    have aux (k) : coef s a b c (.inl x) (.inl y) k = δ j k := by
      rw [h x y k (.inr (avoid hj)),eq]
    simpa [aux,δ] using hw x y
  funext j
  obtain ⟨x,y,eq,_⟩ := hit j
  have aux (k) : w k * coef s a b c (.inl x) (.inl y) k = w k * δ j k := by
    by_cases hk : k ∈ H
    · simp [zero k hk]
    rw [h x y k (.inl hk),eq]
  simpa [aux,δ] using hw x y

omit [DecidableEq X] [DecidableEq Y] in
lemma coreBound (h : Core x₀ y₀ f H s a b c) (hit : Witness x₀ y₀ f H) :
    Fintype.card O ≤ s.card := by
  classical
  let F : (O → K) →ₗ[K] (↥s → K) :=
    { toFun := fun w t => ∑ k, w k * c t.val k
      map_add' := by intros; funext; simp [add_mul,sum_add_distrib]
      map_smul' := by intros; funext; simp only [Pi.smul_apply, RingHom.id_apply, smul_eq_mul, mul_sum, mul_assoc] }
  have inj : Function.Injective F := by
    rw [injective_iff_map_eq_zero]
    intro w hw
    apply independent h hit w
    intro x y
    simp only [coef,mul_sum]
    rw [sum_comm]
    apply sum_eq_zero
    intro t ht
    have e : ∑ k, w k * c t k = 0 := congrFun hw ⟨t,ht⟩
    simp only [mul_left_comm (w _) (a t _ * b t _), ← mul_sum, e, mul_zero]
  have n := LinearMap.finrank_le_finrank_of_injective inj
  rwa [Module.finrank_pi, Module.finrank_pi, Fintype.card_coe] at n

theorem bound {r : ℕ} (hit : Witness x₀ y₀ f (L ∪ R)) (p : Plan K x₀ y₀ f L R r) :
    Fintype.card O + L.card + R.card ≤ r := by
  obtain ⟨I,inst,A,B,C,sz,eq⟩ := p
  have h : Core x₀ y₀ f (L ∪ R) univ A B C := by
    intro x y k _
    rw [eq]; rfl
  have eq' : ∀ y x k, coef univ B A C y x k =
      spec y₀ x₀ (fun y x => f x y) R L y x k := by
    intro y x k
    rw [swap,eq]
    cases x <;> cases y <;> rfl
  obtain ⟨u,A',h₁,r₁,n₁⟩ := peel h (initRows eq subset_union_left)
    (initRows eq' subset_union_right)
  obtain ⟨v,B',h₂,_,n₂⟩ := peel (flipped h₁) r₁
    (R := ∅) (by simp [Rows])
  have n := coreBound (flipped h₂) hit
  rw [card_univ] at n₁
  omega

end Archive.TopPeel
