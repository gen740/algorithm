-- SPDX-License-Identifier: Apache-2.0
import Checker
open Eleven

def main (args : List String) : IO UInt32 := do
  match args with
  | [file,n,w,h,c] =>
    let b ← IO.FS.readBinFile file
    let t := replay b
    let m := fromTable t (t.size-1)
    IO.println s!"nodes {t.size-1} n {m.shape.n} bits {m.shape.bits} w {m.w} h {m.h} c {m.c}"
    if (m.shape.n == n.toNat! && m.shape.bits == 0 && m.w == w.toNat! &&
        m.h == h.toNat! && m.c ≥ c.toNat!) then return 0
    else return 1
  | _ => throw (IO.userError "expected file n w h c")
