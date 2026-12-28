import Std

namespace Archive.Cubes
-- Encode eight signed coefficients in balanced radix 64. In each test,
-- target minus at most three terms has digits bounded by 1+3*2^3 < 32.
abbrev Vec := Int × Int

def vectors (h : Nat) : List Vec :=
  let vals := (List.range (2*h+1)).map fun (n : Nat) => (n:Int)-h
  vals.flatMap fun x => vals.map fun y => (x,y)

def outer (u v w : Vec) : Int :=
  (u.1+64^4*u.2)*(v.1+64^2*v.2)*(w.1+64*w.2)

def terms (h : Nat) : Std.HashSet Int :=
  let vs := vectors h
  .ofList (vs.flatMap fun u => vs.flatMap fun v => vs.map fun w => outer u v w)

def sums (s t : List Int) : Std.HashSet Int :=
  s.foldl (fun acc x => t.foldl (fun a y => a.insert (x+y)) acc) ∅

def digit (n : Nat) : Int := if n%3 == 2 then -1 else ((n%3:Nat):Int)
def encode (n : Nat) : Int :=
  (List.range 8).foldl (fun v i => v + digit (n / 3^i) * 64^i) 0

def census : Array Nat :=
  let one := terms 1
  let wide := terms 2
  let u := one.toList
  let v := wide.toList
  let two := sums u u
  let mixed := sums u v
  (List.range 6561).foldl (fun acc n =>
    let t := encode n
    let k := if t == 0 then 0 else if one.contains t then 1 else if two.contains t then 2
      else if u.any (fun x => two.contains (t-x)) then
        (if v.any (fun x => wide.contains (t-x)) then 3 else 4)
      else if v.any (fun x => wide.contains (t-x)) then 6
      else if v.any (fun x => mixed.contains (t-x)) then 5 else 6
    acc.modify k (·+1)) (Array.replicate 7 0)

-- Separate the 896 pair rescues from 144 triple rescues.
theorem distribution : census = #[1,128,2544,896,2848,144,0] := by native_decide

theorem smallDigit (x : Int) (h : -32 < x) (k : x < 32) (d : 64 ∣ x) : x = 0 := by omega

theorem example1094 : encode 1094 =
    outer (0,1) (0,1) (2,-1) + outer (1,-1) (1,-1) (-1,0) +
    outer (1,1) (1,1) (0,1) := by decide +kernel

theorem example3374 : encode 3374 =
    outer (0,2) (0,1) (0,1) + outer (1,-1) (1,-1) (1,-1) +
    outer (2,0) (1,0) (-1,0) := by decide +kernel


def unit (z : Int) : Bool :=
  let x := z.natAbs
  x != 0 && (x &&& (x-1)) == 0

def slice (n bit offset : Nat) : List Int :=
  ((List.range 8).filter fun i => (i &&& bit) == 0).map fun i =>
    digit (n / 3^(i+offset))

def flat (n bit : Nat) : Bool :=
  let a := slice n bit 0
  let b := slice n bit bit
  (List.range 4).all fun i => (List.range 4).all fun j => a[i]!*b[j]! == a[j]!*b[i]!

def det (a : List Int) := a[0]!*a[3]!-a[1]!*a[2]!

def dyadicClass (code : Nat) : Nat :=
  if code == 0 then 0 else
  let bits := [1,2,4]
  if bits.any (flat code) then (if bits.all (flat code) then 1 else 2) else
  let a := slice code 4 0
  let b := slice code 4 4
  let (a,b) := if det a != 0 then (a,b) else if det b != 0 then (b,a)
               else (List.zipWith (·+·) a b,b)
  let m := a[3]!*b[0]!-a[1]!*b[2]!
  let l := a[3]!*b[1]!-a[1]!*b[3]!
  let o := a[0]!*b[2]!-a[2]!*b[0]!
  let h := a[0]!*b[3]!-a[2]!*b[1]!
  let D := (m-h)^2+4*l*o
  if !(unit (det a) && [o,-l,h-m+o-l].any unit) then 7
  else if D == 0 then 6
  else if D > 0 && (List.range (D.natAbs+1)).any (fun i => i*i == D.natAbs)
    then (if unit D then 2 else 3)
  else if unit D then 4 else 5

theorem dyadicCounts : (List.range 6561).foldl
    (fun acc n => acc.modify (dyadicClass n) (·+1)) (Array.replicate 8 (0:Nat)) =
    #[1,128,4032,384,416,640,960,0] := by native_decide

end Archive.Cubes
