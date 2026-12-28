module
public import Proofs.Rank

@[expose] public section
namespace Archive.Slice
open Matrix Finset

-- Rotate the three ports to put the certified minor on the first port.
-- Scaling operates on the entire tensor, including its zero entries.
structure Table where
  n : ℕ
  m : ℕ
  k : ℕ
  target : Array ℤ

structure Plan where
  size : ℕ
  scale : ℕ
  a : Array ℤ
  b : Array ℤ
  c : Array ℤ

def cell (x : Table) (i j k : ℕ) : ℤ :=
  x.target.getD ((i*x.m+j)*x.k+k) 0

def correct (x : Table) (p : Plan) : Prop :=
  0 < p.scale ∧ ∀ (i : Fin x.n) (j : Fin x.m) (k : Fin x.k),
    (∑ t : Fin p.size, p.a.getD (t.val*x.n+i.val) 0 *
      p.b.getD (t.val*x.m+j.val) 0 * p.c.getD (t.val*x.k+k.val) 0) =
    (p.scale : ℤ) * cell x i j k

instance (x : Table) (p : Plan) : Decidable (correct x p) := by
  unfold correct
  infer_instance

def Has (x : Table) (n : ℕ) : Prop :=
  ∃ a b c : Fin n → ℕ → ℚ,
    ∀ i j k, i < x.n → j < x.m → k < x.k →
      (∑ t, a t i * b t j * c t k) = (cell x i j k : ℚ)

theorem upper (x : Table) (p : Plan) (h : correct x p) : Has x p.size := by
  refine ⟨fun t i => p.a.getD (t.val*x.n+i) 0,fun t j => p.b.getD (t.val*x.m+j) 0,
    fun t k => (p.c.getD (t.val*x.k+k) 0 : ℚ) / p.scale,?_⟩
  intro i j k hi hj hk
  simp only [div_eq_mul_inv,← mul_assoc,← sum_mul]
  rw [← div_eq_mul_inv]
  have nz : (p.scale : ℚ) ≠ 0 := Nat.cast_ne_zero.mpr h.1.ne'
  rw [div_eq_iff nz,mul_comm (cell _ _ _ _ : ℚ)]
  exact_mod_cast h.2 ⟨i,hi⟩ ⟨j,hj⟩ ⟨k,hk⟩

structure Minor where
  size : ℕ
  rows : Array ℕ
  ys : Array ℕ
  zs : Array ℕ
  inv : Array ℤ

def minorOK (x : Table) (u : Minor) : Prop :=
  (∀ i : Fin u.size, u.rows.getD i.val 0 < x.n ∧ u.ys.getD i.val 0 < x.m ∧
    u.zs.getD i.val 0 < x.k) ∧
  ∀ i j : Fin u.size,
    (∑ k : Fin u.size, cell x (u.rows.getD i.val 0) (u.ys.getD k.val 0)
      (u.zs.getD k.val 0) * u.inv.getD (k.val*u.size+j.val) 0) = if i=j then 1 else 0

instance (x : Table) (u : Minor) : Decidable (minorOK x u) := by
  unfold minorOK
  infer_instance

theorem lower (x : Table) (u : Minor) (h : minorOK x u) {n : ℕ}
    (p : Has x n) : u.size ≤ n := by
  obtain ⟨a,b,c,eq⟩ := p
  let A : Matrix (Fin u.size) (Fin n) ℚ := Matrix.of fun i t => a t (u.rows.getD i.val 0)
  let B : Matrix (Fin n) (Fin u.size) ℚ := Matrix.of fun t k =>
    b t (u.ys.getD k.val 0) * c t (u.zs.getD k.val 0)
  let C : Matrix (Fin u.size) (Fin u.size) ℚ := Matrix.of fun k j =>
    u.inv.getD (k.val*u.size+j.val) 0
  have e : A * (B*C) = 1 := by
    rw [← Matrix.mul_assoc]
    ext i j
    have aux (k : Fin u.size) : (A*B) i k = (cell x (u.rows.getD i.val 0)
        (u.ys.getD k.val 0) (u.zs.getD k.val 0) : ℚ) := by
      simpa [A,B,mul_apply,mul_assoc] using eq _ _ _ (h.1 i).1 (h.1 k).2.1 (h.1 k).2.2
    rw [mul_apply,one_apply]
    simp only [aux,C,of_apply]
    exact_mod_cast h.2 i j
  have d := (rank_mul_le_left A (B*C)).trans (rank_le_card_width A)
  simpa [e,rank_one] using d
end Archive.Slice
