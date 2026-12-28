module
public import Proofs.Rank

@[expose] public section
namespace Archive.TypedMatch
open Matrix

-- Non-missing pairs in order 00,02,01,22,21,11.
def weights (a b c : ℕ) : Fin 6 → ℕ := ![a*a,a*c,a*b,c*c,c*b,b*b]
def score (w : Fin 6 → ℕ) (xs : List (Fin 6)) : ℕ := (xs.map w).sum
def original := weights 19 5 18
def small := weights 7 5 6

-- One empty state, six singletons and six residues for plural matches.
def state (xs : List (Fin 6)) : ℕ :=
  match xs with
  | [] => 0
  | [i] => 1 + i.val
  | _ => 7 + score original xs % 6

def decode (n : ℕ) : ℕ :=
  if n = 0 then 0 else if n = 49 then 1 else if n = 42 then 2 else
  if n = 35 then 3 else if n = 36 then 4 else if n = 30 then 5 else
  if n = 25 then 6 else 7 + n % 6

theorem residue (xs : List (Fin 6)) : score small xs % 6 = score original xs % 6 := by
  have mod6 : ∀ i, small i % 6 = original i % 6 := by decide +kernel
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    change (small x + score small xs) % 6 = (original x + score original xs) % 6
    rw [Nat.add_mod, mod6, ih, ← Nat.add_mod]

theorem recover (xs : List (Fin 6)) : decode (score small xs) = state xs := by
  match xs with
  | [] => rfl
  | [x] => fin_cases x <;> rfl
  | x::y::zs =>
    have h : ∀ i, 25 ≤ small i := by decide +kernel
    have lo : 50 ≤ score small (x::y::zs) := by
      change 50 ≤ small x + (small y + score small zs)
      have := h x
      have := h y
      omega
    change _ = 7 + score original (x::y::zs) % 6
    rw [← residue]
    unfold decode
    split_ifs <;> omega

-- A short collision already rules out every smaller positive alphabet,
-- including decoders that have no 50 threshold and arbitrary lookup tables.
def collision (w : Fin 6 → ℕ) : Bool :=
  (List.finRange 6).any fun i => (List.finRange 6).any fun j =>
    (i != j && w i == w j) || (List.finRange 6).any fun k =>
      (w i == w j + w k) || (List.finRange 6).any fun l => w i == w j + w k + w l

set_option maxHeartbeats 4000000 in
theorem smaller : ∀ a b c : Fin 7, 0 < a → a < b → b < c →
    collision (weights a.val b.val c.val) = true := by decide +kernel

theorem obstruction (w : Fin 6 → ℕ) (h : collision w = true) (d : ℕ → ℕ) :
    ¬ ∀ xs, d (score w xs) = state xs := by
  intro ok
  simp only [collision, List.any_eq_true, Bool.or_eq_true, Bool.and_eq_true,
    bne_iff_ne, beq_iff_eq] at h
  obtain ⟨i,_,j,_,key⟩ := h
  have one : d (w i) = 1 + i.val := by simpa [score, state] using ok [i]
  rcases key with ⟨ne,eq⟩ | ⟨k,_,pair|triple⟩
  · have other : d (w j) = 1 + j.val := by simpa [score, state] using ok [j]
    rw [eq,other] at one
    omega
  · have two : d (w j + w k) = 7 + score original [j,k] % 6 := by
      simpa only [score, state, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil,
        Nat.add_zero] using ok [j,k]
    rw [pair,two] at one
    omega
  · obtain ⟨l,_,eq⟩ := triple
    have three : d (w j + w k + w l) = 7 + score original [j,k,l] % 6 := by
      simpa only [score, state, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil,
        Nat.add_zero, Nat.add_assoc] using ok [j,k,l]
    rw [eq,three] at one
    omega

theorem noSmall (a b c : Fin 7) (ha : 0 < a) (hb : a < b) (hc : b < c) (d : ℕ → ℕ) :
    ¬ ∀ xs, d (score (weights a.val b.val c.val) xs) = state xs :=
  obstruction _ (smaller a b c ha hb hc) d

end Archive.TypedMatch
