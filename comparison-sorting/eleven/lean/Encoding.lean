-- SPDX-License-Identifier: Apache-2.0
import Checker
namespace Eleven
@[inline] def digit (b : UInt8) : UInt8 :=
  if b ≥ 97 then b - 71 else if b ≥ 65 then b - 65
  else if b ≥ 48 then b + 4 else if b == 43 then 62 else 63

def unpack (n : Nat) (chunks : List String) : ByteArray := Id.run do
  let mut out := ByteArray.emptyWithCapacity n
  for text in chunks do
    let s := text.toUTF8
    for i in [0:s.size:4] do
      let a := digit s[i]!
      let b := digit s[i+1]!
      let c := digit s[i+2]!
      let d := digit s[i+3]!
      out := out.push ((a <<< 2) ||| (b >>> 4))
      if s[i+2]! != 61 then out := out.push ((b <<< 4) ||| (c >>> 2))
      if s[i+3]! != 61 then out := out.push ((c <<< 6) ||| d)
  return out

def accepts (b : ByteArray) (n w h c : Nat) : Bool :=
  let m := result b
  m.shape.n == n && m.shape.bits == 0 && m.w == w && m.h == h && m.c == c

theorem verified {b : ByteArray} {n w h c : Nat} (ok : accepts b n w h c) :
    Sound ⟨⟨n,0⟩,w,h,c⟩ := by
  have hs : Sound (result b) := result_sound b
  unfold accepts at ok
  generalize result b = m at ok hs
  rcases m with ⟨⟨a,t⟩,x,y,z⟩
  simp only [Bool.and_eq_true,beq_iff_eq] at ok
  obtain ⟨⟨⟨⟨rfl,rfl⟩,rfl⟩,rfl⟩,rfl⟩ := ok
  exact @hs
end Eleven
