-- SPDX-License-Identifier: Apache-2.0
import Lower
namespace Eleven
abbrev Table := Array Claim
def Verified (t : Table) : Prop := ∀ m ∈ t, Sound m
def terminal : Claim := ⟨⟨0,0⟩,1,0,0⟩
def fromTable (t : Table) (i : Nat) : Claim := t.getD i terminal
theorem refOk {t : Table} (vt : Verified t) (i : Nat) : Sound (fromTable t i) := by
  unfold fromTable
  rw [Array.getD_eq_getD_getElem?]
  cases h : t[i]? with
  | none => exact start
  | some m =>
    obtain ⟨hi,he⟩ := Array.getElem?_eq_some_iff.mp h
    subst m
    exact vt _ (Array.getElem_mem hi)

@[inline] def byte (b : ByteArray) (i : Nat) : Nat :=
  if h : i < b.size then b[i].toNat else 0
@[inline] def u16 (b : ByteArray) (i : Nat) : Nat :=
  byte b i + 256 * byte b (i+1)
@[inline] def u32 (b : ByteArray) (i : Nat) : Nat :=
  u16 b i + 65536 * u16 b (i+2)
@[inline] def u48 (b : ByteArray) (i : Nat) : Nat :=
  u32 b i + 4294967296 * u16 b (i+4)
def readClaim (b : ByteArray) (i : Nat) : Claim :=
  ⟨⟨byte b i, u48 b (i+1) + (u16 b (i+7) <<< 48)⟩,
    u32 b (i+17), byte b (i+21), u32 b (i+22)⟩
def part (t : Table) (b : ByteArray) (i : Nat) : Part :=
  let f := u48 b (i+4)
  ⟨fromTable t (u32 b i), ⟨decide (f ≥ 2^44), f % 2^44, u48 b (i+10)⟩⟩
def edge (t : Table) (b : ByteArray) (k : Nat) : Edge :=
  ⟨part t b k, part t b (k+16)⟩

def pairs (p : Shape) : List (Nat × Nat) :=
  (List.range p.n).flatMap fun j =>
    ((List.range j).filter fun i => !p.has i j && !p.has j i).map fun i => (i,j)

def audit (i j : Nat) (edges : Nat → Edge) (m : Claim) : Bool :=
  decide (i < j) && decide (j < m.shape.n) &&
    consistent m i j (edges 0) &&
    (m.c == 0 || (decide (1 < m.w) &&
      (pairs m.shape).zipIdx.all fun z => sufficient m z.1.1 z.1.2 (edges z.2)))

def check (t : Table) (b : ByteArray) (pos : Nat) (m : Claim) : Bool :=
  let v := byte b (pos+26)
  audit (v/16) (v%16) (fun k => edge t b (pos+28+32*k)) m

theorem edgeL {t : Table} (vt : Verified t) (b : ByteArray) (pos : Nat) :
    Sound (edge t b pos).l.m := refOk vt (u32 b pos)
theorem edgeR {t : Table} (vt : Verified t) (b : ByteArray) (pos : Nat) :
    Sound (edge t b pos).r.m := refOk vt (u32 b (pos+16))

theorem zipped {X : Type} {v : X} {l : List X} (mem : v ∈ l) :
    ∃ k, (v,k) ∈ l.zipIdx := by
  obtain ⟨k,ki,ke⟩ := List.mem_iff_getElem.mp mem
  refine ⟨k,List.mem_iff_getElem.mpr ⟨k,by simpa using ki,?_⟩⟩
  rw [List.getElem_zipIdx,ke,Nat.zero_add]

theorem soundAudit (i j : Nat) (edges : Nat → Edge) (m : Claim)
    (hl : ∀ k, Sound (edges k).l.m) (hr : ∀ k, Sound (edges k).r.m)
    (ok : audit i j edges m) : Sound m := by
  simp only [audit,Bool.and_eq_true,Bool.or_eq_true,beq_iff_eq,decide_eq_true_eq,
    List.all_eq_true] at ok
  obtain ⟨⟨⟨lt,hj⟩,consistent'⟩,cond⟩ := ok
  apply general
  · intro α Q na test s v H D
    exact edgeCap H D (Nat.lt_trans lt hj) hj (Nat.ne_of_lt lt)
      (hl 0) (hr 0) consistent'
  rcases cond with z|⟨big,all⟩
  · exact Or.inl z
  refine Or.inr ⟨big,?_⟩
  intro i j ij jn un
  have mem : (i,j) ∈ pairs m.shape := by
    apply List.mem_flatMap.mpr
    refine ⟨j,List.mem_range.mpr jn,List.mem_map.mpr ⟨i,?_,rfl⟩⟩
    exact List.mem_filter.mpr ⟨List.mem_range.mpr ij,by simp [un.1,un.2]⟩
  obtain ⟨k,kp⟩ := zipped mem
  exact ⟨edges k,hl k,hr k,all ((i,j),k) kp⟩

theorem soundCheck {t : Table} (vt : Verified t) (b : ByteArray) (pos : Nat) (m : Claim)
    (ok : check t b pos m) : Sound m :=
  soundAudit _ _ (fun k => edge t b (pos+28+32*k)) m (fun _ => edgeL vt b _)
    (fun _ => edgeR vt b _) ok

def readAll (b : ByteArray) : Nat → Nat → Table → Table
  | 0, _, _ => #[]
  | fuel+1, pos, t =>
    if pos == b.size then t
    else
      let m := readClaim b pos
      let next := pos + 28 + 32 * byte b (pos+27)
      if next ≤ b.size && m.shape.n ≤ 11 && check t b pos m then
        readAll b fuel next (t.push m)
      else #[]

theorem safe (b : ByteArray) (fuel pos : Nat) (t : Table) (vt : Verified t) :
    Verified (readAll b fuel pos t) := by
  induction fuel generalizing pos t with
  | zero => simp [readAll,Verified]
  | succ n ih =>
    rw [readAll]
    split
    · exact vt
    · dsimp only
      split
      · rename_i c
        apply ih
        intro m mem
        rcases Array.mem_push.mp mem with h|rfl
        · exact vt m h
        · exact soundCheck vt _ _ _ (Bool.and_eq_true_iff.mp c).2
      · simp [Verified]

def replay (b : ByteArray) := readAll b (b.size / 28 + 2) 0 #[terminal]
def result (b : ByteArray) : Claim :=
  let t := replay b
  fromTable t (t.size-1)

theorem result_sound (b : ByteArray) : Sound (result b) := by
  apply refOk
  apply safe
  intro m h
  simp at h
  subst m
  exact start
end Eleven
