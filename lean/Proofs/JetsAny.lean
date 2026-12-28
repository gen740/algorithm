module
public import Proofs.TopRank
public import Mathlib.Data.Sym.Card
public import Mathlib.Data.Nat.Prime.Nth
public import Mathlib.Data.Nat.Prime.Infinite
public import Mathlib.Data.Nat.Factors

@[expose] public section
namespace Archive.JetsAny
open Archive.TopPeel Finset
variable {d m n : ℕ}

-- Homogenize in a dummy variable numbered 0. An index of degree j ≤ m
-- contains m-j copies of 0, and αᵢ copies of i for every real variable i.
abbrev Multi (d m : ℕ) := Sym (Fin (d+1)) m

def base (d m : ℕ) : Multi d m := Sym.replicate m 0

def join (x : Multi d m) (y : Multi d n) : Multi d (m+n) :=
  ⟨x.val + y.val, by rw [Multiset.card_add,x.property,y.property]⟩

lemma split (z : Multi d (m+n)) : ∃ x : Multi d m, ∃ y : Multi d n, join x y = z := by
  let l := z.val.toList
  have len : l.length = m+n := by simp [l]
  refine ⟨⟨↑(l.take m),?_⟩,⟨↑(l.drop m),?_⟩,?_⟩
  · simp [List.length_take,len]
  · simp [len]
  · apply Subtype.ext
    change (↑(l.take m) : Multiset (Fin (d+1))) + (↑(l.drop m) : Multiset (Fin (d+1))) = z.val
    rw [Multiset.coe_add,List.take_append_drop]
    exact Multiset.coe_toList _

def Top (S : Finset (Multi d m)) : Prop := ∀ z ∈ S, (0 : Fin (d+1)) ∉ z.val

lemma hit (hm : 0 < m) (hn : 0 < n) {L R : Finset (Multi d (m+n))}
    (hl : Top L) (hr : Top R) : Witness (base d m) (base d n) join (L ∪ R) := by
  intro z
  obtain ⟨x,y,rfl⟩ := split z
  refine ⟨x,y,rfl,?_⟩
  intro h
  have no : (0 : Fin (d+1)) ∉ (join x y).val := (mem_union.mp h).elim (hl _) (hr _)
  rw [join,Multiset.mem_add] at no
  constructor
  · rintro rfl
    exact no (.inl (Sym.mem_replicate.mpr ⟨hm.ne',rfl⟩))
  · rintro rfl
    exact no (.inr (Sym.mem_replicate.mpr ⟨hn.ne',rfl⟩))

noncomputable def prime (i : Fin (d+1)) := Nat.nth Nat.Prime i.val
noncomputable def code (x : Multi d m) := (x.val.map prime).prod

lemma recover (x : Multi d m) : x.val.map prime = ↑(code x).primeFactorsList := by
  let l := (x.val.map prime).toList
  have p : l.prod = code x := by
    unfold l
    rw [← Multiset.prod_coe,Multiset.coe_toList]; rfl
  have hp : ∀ q ∈ l, Nat.Prime q := by
    intro q h
    obtain ⟨i,_,rfl⟩ := Multiset.mem_map.mp (Multiset.mem_toList.mp h)
    exact Nat.nth_mem_of_infinite Nat.infinite_setOfPred_prime i.val
  have perm := Multiset.coe_eq_coe.mpr (Nat.primeFactorsList_unique p hp)
  simpa only [l,Multiset.coe_toList] using perm

lemma distinct : Function.Injective (code (d := d) (m := m)) := by
  intro x y eq
  have inj : Function.Injective (prime (d := d)) :=
    (Nat.nth_strictMono Nat.infinite_setOfPred_prime).injective.comp Fin.val_injective
  apply Subtype.ext
  apply Multiset.map_injective inj
  rw [recover,eq,← recover]

lemma count : Fintype.card (Multi d m) = (d+m).choose m := by
  rw [Sym.card_sym_eq_choose,Fintype.card_fin,show d+1+m-1 = d+m by omega]

-- All low coefficients on each side, plus any selection of independent
-- degree m+n inputs. Products above m+n are discarded.
theorem minimum (K : Type) [Field K] [CharZero K] (hm : 0 < m) (hn : 0 < n)
    {L R : Finset (Multi d (m+n))} (hl : Top L) (hr : Top R) :
    IsLeast {r | Plan K (base d m) (base d n) join L R r}
      ((d+(m+n)).choose (m+n) + L.card + R.card) := by
  rw [← count]
  apply Archive.TopRank.minimum (fun x => (code x : K)) (fun y => (code y : K))
    (fun z => (code z : K)) (Nat.cast_injective.comp distinct) _ (hit hm hn hl hr)
  intro x y
  simp [code,join,Multiset.map_add,Multiset.prod_add]

end Archive.JetsAny
