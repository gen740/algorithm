module
public import Proofs.BlockBound

@[expose] public section
namespace Archive.Relabel
open Archive.ThreeTerms Archive.BlockBound Matrix Finset
set_option maxRecDepth 8000
set_option maxHeartbeats 3000000

-- Lexicographic order of the six permutations of three letters.
def comp : D → D → D := ![![0, 1, 2, 3, 4, 5], ![1, 0, 4, 5, 2, 3], ![2, 3, 0, 1, 5, 4], ![3, 2, 5, 4, 0, 1], ![4, 5, 1, 0, 3, 2], ![5, 4, 3, 2, 1, 0]]
def X : D → Block := ![!![1, 0; 0, 1], !![1, 0; -1, -1], !![0, 1; 1, 0], !![-1, -1; 1, 0], !![0, 1; -1, -1], !![-1, -1; 0, 1]]
def lift6 (p : P) : D → ℚ := (![![![2, 2, 0, 0, -2, -2], ![0, -2, 2, -2, 2, 0]], ![![0, 0, 2, 2, -2, -2], ![2, -2, 0, -2, 0, 2]]] : I → I → D → ℚ) p.1 p.2
def left : Fin 9 → D → ℚ := ![![1, 1, 1, 1, 1, 1], ![1, -1, -1, 1, 1, -1], ![2, 1, 0, 0, -2, -1], ![2, 2, -1, -1, -1, -1], ![1, 0, 1, 0, -1, -1], ![1, 1, -1, 0, -1, 0], ![1, 1, 1, 1, -2, -2], ![0, 1, -1, -1, 1, 0], ![-1, 0, 1, 1, 0, -1]]
def right : Fin 9 → D → ℚ := ![![1, 1, 1, 1, 1, 1], ![1, -1, -1, 1, 1, -1], ![0, 1, 1, 0, 0, -2], ![1, 0, 1, 0, -1, -1], ![2, -2, 1, -1, -1, 1], ![-1, 1, -2, -1, 2, 1], ![-1, 1, 0, 0, 1, -1], ![2, -1, 2, -1, -1, -1], ![-1, 2, -1, -1, 2, -1]]
def out6 : Fin 9 → D → ℚ := ![![1, 1, 1, 1, 1, 1], ![1, -1, -1, 1, 1, -1], ![-2, 0, 4, 2, 0, -4], ![4, 2, -4, -2, -2, 2], ![0, -2, 2, -2, 2, 0], ![2, 2, 0, 0, -2, -2], ![2, -2, -2, -4, 2, 4], ![-2, 0, 2, 0, 2, -2], ![0, 0, 2, 2, -2, -2]]

def entry (i j k : D) : ℚ := if comp i j = k then 1 else 0
def liftP (p : P) (i : D) := lift6 p i / 6

def Plan (n : ℕ) : Prop :=
  ∃ a b c : Fin n → D → ℚ, ∀ i j k,
    ∑ r, a r i * (b r j * c r k) = entry i j k

lemma compRight : ∀ i : D, comp i 0 = i := by decide

lemma span : ∀ p q : P, ∑ i, liftP p i * val (X i) q = if p = q then 1 else 0 := by
  decide +kernel

lemma actX : ∀ i : D, ∀ s u t v : I,
    act (X i) s u t v = ∑ j, liftP (v,t) j * X (comp i j) u s := by
  decide +kernel

theorem noEight : ¬Plan 8 := by
  rintro ⟨a,b,c,h⟩
  let L : Matrix D T ℚ := Matrix.of fun k r => b r 0 * c r k
  have hl : L * Matrix.of a = 1 := by
    ext i j
    rw [mul_apply,one_apply]
    simpa only [L,of_apply,entry,compRight,mul_comm (a _ _),eq_comm] using h j 0 i
  apply Archive.BlockBound.noEight (Matrix.of a) L hl X liftP span
    (fun r s u => ∑ k, X k u s * c r k)
    (fun r t v => ∑ j, liftP (v,t) j * b r j)
  intro i s u t v
  have aux (j : D) :
      X (comp i j) u s = ∑ r, a r i * ((∑ k, X k u s * c r k) * b r j) := by
    calc
      _ = ∑ k, X k u s * entry i j k := by simp [entry]
      _ = _ := by
        simp only [← h,mul_sum,sum_mul]
        rw [sum_comm]
        apply sum_congr rfl
        intro r _
        apply sum_congr rfl
        intros; ring
  rw [actX]
  simp only [aux,mul_sum,of_apply]
  rw [sum_comm]
  apply sum_congr rfl
  intro r _
  apply sum_congr rfl
  intros; ring

theorem upper : Plan 9 := by
  refine ⟨left,right,fun r k => out6 r k / 6,?_⟩
  decide +kernel


lemma extend {n : ℕ} (h : Plan n) : Plan (n+1) := by
  obtain ⟨a,b,c,eq⟩ := h
  let pad (w : Fin n → D → ℚ) : Fin (n+1) → D → ℚ :=
    Fin.lastCases (motive := fun _ => D → ℚ) 0 w
  refine ⟨pad a,pad b,pad c,?_⟩
  intro i j k
  rw [Fin.sum_univ_castSucc]
  simpa only [pad,Fin.lastCases_castSucc,Fin.lastCases_last,Pi.zero_apply,
    zero_mul,add_zero] using eq i j k

theorem minimum : IsLeast {r | Plan r} 9 := by
  refine ⟨upper,?_⟩
  intro n hp
  change Plan n at hp
  by_contra hn
  have ext (m : ℕ) (hm : n ≤ m) : Plan m := by
    induction hm with
    | refl => exact hp
    | step _ ih => exact extend ih
  exact noEight (ext 8 (by omega))

end Archive.Relabel
