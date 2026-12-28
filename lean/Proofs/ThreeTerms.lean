module
public import Mathlib.LinearAlgebra.Matrix.Rank
public import Mathlib.Tactic.FinCases
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.LinearCombination

@[expose] public section
namespace Archive.ThreeTerms
open Matrix Finset
abbrev I := Fin 2
abbrev V := I → I → ℚ
abbrev Block := Matrix I I ℚ

def det (x : Block) := x 0 0 * x 1 1 - x 0 1 * x 1 0
def pair (x y : Block) :=
  x 0 0 * y 1 1 + x 1 1 * y 0 0 - x 0 1 * y 1 0 - x 1 0 * y 0 1

-- Left multiplication by x acts on two columns independently.
def act (x : Block) (s i t j : I) : ℚ := if s = t then x i j else 0
def tr (a b : V) (i j : I) := a 0 i * b 0 j + a 1 i * b 1 j

lemma singular (x : Block) (a b c d e f : V)
    (h : ∀ s i t j, act x s i t j =
      a s i * b t j + c s i * d t j + e s i * f t j) : det x = 0 := by
  let E (u : V) : I ⊕ I → ℚ := Sum.elim (u 0) (u 1)
  let A : Matrix (I ⊕ I) (Fin 3) ℚ := Matrix.of fun i => ![E a i, E c i, E e i]
  let B : Matrix (Fin 3) (I ⊕ I) ℚ := Matrix.of ![E b,E d,E f]
  have H : A * B = fromBlocks x 0 0 x := by
    ext i j
    cases i with
    | inl i =>
      cases j with
      | inl j => simpa [A,B,E,mul_apply,Fin.sum_univ_succ,act,add_assoc] using (h 0 i 0 j).symm
      | inr j => simpa [A,B,E,mul_apply,Fin.sum_univ_succ,act,add_assoc] using (h 0 i 1 j).symm
    | inr i =>
      cases j with
      | inl j => simpa [A,B,E,mul_apply,Fin.sum_univ_succ,act,add_assoc] using (h 1 i 0 j).symm
      | inr j => simpa [A,B,E,mul_apply,Fin.sum_univ_succ,act,add_assoc] using (h 1 i 1 j).symm
  by_contra hn
  have ne : x.det ≠ 0 := by rw [det_fin_two]; exact hn
  have r := (rank_mul_le_left A B).trans (rank_le_card_width A)
  rw [H,rank_of_det_ne_zero (by rw [det_fromBlocks_zero₂₁]; exact mul_ne_zero ne ne)] at r
  simp [I] at r

-- In a two-term decomposition of a nonzero action, either term's
-- partial trace determines the entire left factor.
lemma traceTwo (x : Block) (a b c d : V) (u : ℚ)
    (h : ∀ s i t j, act x s i t j = a s i * b t j + u * (c s i * d t j))
    {k l : I} (nz : x k l ≠ 0) (i j : I) : x i j = u * tr c d i j := by
  have rel (i j k l : I) :
      x i j * x k l = u * (x i j * (c 1 k * d 1 l) + x k l * (c 0 i * d 0 j)) := by
    have p := h 0 i 0 j
    have q := h 1 k 1 l
    have r := h 0 i 1 l
    have z := h 1 k 0 j
    simp [act] at p q r z
    rw [p,q]
    linear_combination -(a 1 k * b 0 j) * r + (u * c 0 i * d 1 l) * z
  have t : x k l = u * tr c d k l := by
    apply mul_left_cancel₀ nz
    rw [rel]
    unfold tr
    ring
  apply mul_left_cancel₀ nz
  unfold tr at t ⊢
  linear_combination rel i j k l + rel k l i j - x i j * t


def Slice (x : Block) (a b c d e f : V) (u v : ℚ) : Prop :=
  ∀ s i t j, act x s i t j =
    a s i * b t j + u * (c s i * d t j) + v * (e s i * f t j)

lemma degenerate {x : Block} {a b c d e f : V} {u v : ℚ}
    (h : Slice x a b c d e f u v) : det x = 0 := by
  apply singular x a b (fun s i => u * c s i) d (fun s i => v * e s i) f
  intros; rw [h]; ring

lemma clash {x y : Block} {a b g l c d e f : V} {u v w z : ℚ}
    (h : Slice x a b c d e f u v) (k : Slice y g l c d e f w z)
    (hu : u ≠ 0) (hw : w ≠ 0) : pair x y = 0 := by
  have r : det (w • x - u • y) = 0 := by
    apply singular _ (fun s i => w * a s i) b (fun s i => -u * g s i) l
      (fun s i => (w*v-u*z) * e s i) f
    intro s i t j
    have eq : act (w • x - u • y) s i t j = w * act x s i t j - u * act y s i t j := by
      by_cases p : s = t <;> simp [act,p]
    rw [eq,h,k]; ring
  have dx := degenerate h
  have dy := degenerate k
  apply mul_left_cancel₀ (mul_ne_zero hu hw)
  simp only [det,Matrix.sub_apply,Matrix.smul_apply,smul_eq_mul] at r dx dy
  unfold pair
  linear_combination w^2 * dx + u^2 * dy - r

lemma revSlice {x : Block} {a b c d e f : V} {u v : ℚ}
    (h : Slice x a b c d e f u v) : Slice x a b e f c d v u := by
  intro s i t j
  rw [h]; ring

lemma singleTrace {x : Block} {a b c d e f : V} {u v : ℚ}
    (h : Slice x a b c d e f u v) (hv : v = 0)
    {k l : I} (nz : x k l ≠ 0) (i j : I) : x i j = u * tr c d i j := by
  apply traceTwo x a b c d u _ nz
  intro s i t j
  rw [h,hv,zero_mul,add_zero]

abbrev P := I × I
def val (x : Block) (p : P) := x p.1 p.2

-- An alleged length n+2 formula for an n-dimensional unital algebra
-- gives one private product per basis vector and two shared products.
theorem impossible {J : Type} [Fintype J] (x : J → Block)
    (R : P → J → ℚ)
    (span : ∀ p q : P, ∑ i, R p i * val (x i) q = if p = q then 1 else 0)
    (a b : J → V) (c d e f : V) (u v : J → ℚ)
    (h : ∀ i, Slice (x i) (a i) (b i) c d e f (u i) (v i)) : False := by
  have both (i : J) (hu : u i ≠ 0) (hv : v i ≠ 0) (k l : I) : x i k l = 0 := by
    have ortho (j : J) : pair (x i) (x j) = 0 := by
      by_cases hw : u j = 0
      · by_cases hz : v j = 0
        · have zero (p q : I) : x j p q = 0 := by
            by_contra nz
            apply nz
            simpa [hw] using singleTrace (h j) hz nz p q
          simp [pair,zero]
        exact clash (revSlice (h i)) (revSlice (h j)) hv hz
      exact clash (h i) (h j) hu hw
    have aux (p : P) : (∑ j, R p j * pair (x i) (x j)) = 0 := by simp [ortho]
    have s (p : P) (k l : I) :
        ∑ j, R p j * x j k l = if p = (k,l) then 1 else 0 := span p (k,l)
    have w := aux (1-k,1-l)
    simp only [pair,mul_sub,mul_add,mul_left_comm (R _ _) (x i _ _),
      sum_sub_distrib,sum_add_distrib,← mul_sum,s] at w
    fin_cases k <;> fin_cases l <;> simpa using w
  have decomp (i : J) : ∃ r s : ℚ, ∀ k l, x i k l = r * tr c d k l + s * tr e f k l := by
    by_cases z : ∀ k l, x i k l = 0
    · exact ⟨0,0,by simp [z]⟩
    push Not at z
    obtain ⟨k,l,nz⟩ := z
    by_cases hu : u i = 0
    · exact ⟨0,v i,by simpa using singleTrace (revSlice (h i)) hu nz⟩
    have hv : v i = 0 := by by_contra ne; exact nz (both i hu ne k l)
    exact ⟨u i,0,by simpa using singleTrace (h i) hv nz⟩
  choose r s hs using decomp
  let A : Matrix P I ℚ := Matrix.of fun p => ![∑ i, R p i * r i, ∑ i, R p i * s i]
  let B : Matrix I P ℚ := Matrix.of ![fun p => tr c d p.1 p.2, fun p => tr e f p.1 p.2]
  have eq : A * B = 1 := by
    ext p q
    rw [one_apply,← span]
    simp [A,B,val,hs,mul_apply,Fin.sum_univ_two,mul_add,sum_add_distrib,sum_mul,mul_assoc]
  have rn := (rank_mul_le_left A B).trans (rank_le_card_width A)
  rw [eq,rank_one] at rn
  simp [P,I] at rn

end Archive.ThreeTerms
