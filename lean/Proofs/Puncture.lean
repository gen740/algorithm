module
public import Proofs.Hole

@[expose] public section
namespace Archive.Puncture
open Finset
abbrev Cube (d : ℕ) := Fin d → Bool
variable {d : ℕ}

def zero (d : ℕ) : Cube d := fun _ => false
def join (x y : Cube d) : Cube d := fun i => x i ^^ y i
def bit (a b : Bool) : ℚ := if a && b then -1 else 1
def chi (a b : Cube d) := ∏ i, bit (a i) (b i)

lemma localSum (u v w : Bool) : (∑ b, bit b w * (bit b u * bit b v)) =
    if (u ^^ v) = w then (2 : ℚ) else 0 := by
  cases u <;> cases v <;> cases w <;> decide +kernel

lemma walsh (x y z : Cube d) :
    ∑ t, chi t z * (chi t x * chi t y) =
      if join x y = z then (2 : ℚ)^d else 0 := by
  simp only [chi,← prod_mul_distrib]
  rw [← Fintype.prod_sum (κ := fun _ => Bool)
    (fun i b => bit b (z i) * (bit b (x i) * bit b (y i)))]
  simp only [localSum]
  split
  · rename_i h
    have g (i) : (x i ^^ y i) = z i := congrFun h i
    simp [g]
  · rename_i h
    obtain ⟨i,hi⟩ := Function.ne_iff.mp h
    exact prod_eq_zero (mem_univ i) (ite_eq_right hi)

abbrev Keep (p : Cube d) := {x : Cube d // x ≠ p}

def target {p : Cube d} (x y z : Keep p) : ℚ :=
  if join x.val y.val = z.val then 1 else 0

def Plan (p : Cube d) (n : ℕ) : Prop :=
  ∃ (T : Type) (_ : Fintype T) (a b c : T → Keep p → ℚ), Fintype.card T = n ∧
    ∀ i j k, ∑ t, c t k * (a t i * b t j) = target i j k

theorem upper (p : Cube d) : Plan p (2^d) := by
  refine ⟨Cube d,inferInstance,fun t i => chi t i.val,fun t i => chi t i.val,
    fun t i => (2^d : ℚ)⁻¹ * chi t i.val,by simp [Cube],?_⟩
  intro i j k
  simp only [mul_assoc,← mul_sum,walsh,target]
  split <;> simp

lemma size (p : Cube d) : Fintype.card (Keep p) = 2^d - 1 := by
  simp [Keep,Cube]

theorem lower {p : Cube d} (hd : 2 ≤ d) (hp : p ≠ zero d)
    {n : ℕ} (h : Plan p n) : 2^d ≤ n := by
  obtain ⟨T,inst,a,b,c,rfl,eq⟩ := h
  let z : Keep p := ⟨zero d,hp.symm⟩
  have more : 1 < Fintype.card (Keep p) := by
    rw [size]
    have : 2^2 ≤ (2:ℕ)^d := Nat.pow_le_pow_right (by decide) hd
    omega
  obtain ⟨x,hx⟩ := Fintype.exists_ne_of_one_lt_card more z
  have ne : join x.val p ≠ p := by
    intro e
    apply hx
    apply Subtype.ext
    funext i
    have hi := congrFun e i
    change (x.val i ^^ p i) = p i at hi
    change x.val i = false
    cases g : x.val i <;> cases f : p i <;> simp [g,f] at hi ⊢
  let y : Keep p := ⟨join x.val p,ne⟩
  have mul : join x.val y.val = p := by
    funext i
    change (x.val i ^^ (x.val i ^^ p i)) = p i
    cases x.val i <;> cases p i <;> rfl
  have lz (j : Keep p) : join z.val j.val = j.val := by funext i; simp [join,z,zero]
  have rz : join y.val z.val = y.val := by funext i; simp [join,z,zero]
  have sq : join x.val x.val = z.val := by funext i; simp [join,z,zero]
  have gap : Fintype.card (Keep p) < Fintype.card T := by
    apply Archive.Hole.gap a b c z x y
    · intro j k; simp [eq,target,lz,Subtype.val_inj,eq_comm]
    · intro k; simp [eq,target,rz,Subtype.val_inj,eq_comm]
    · intro k; simp [eq,target,sq,Subtype.val_inj,eq_comm]
    · intro k; simp [eq,target,mul,k.property.symm]
  rw [size] at gap
  omega

theorem minimum (hd : 2 ≤ d) (p : Cube d) (hp : p ≠ zero d) :
    IsLeast {r | Plan p r} (2^d) :=
  ⟨upper p,fun _ h => lower hd hp h⟩

end Archive.Puncture
