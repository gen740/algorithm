"""Audit the compiled proof set and fail on dependencies outside the declared trust boundary."""
import re
from pathlib import Path
import subprocess
import sys

base = Path(__file__).resolve().parent
modules = sorted((base / "Proofs").glob("*.lean"))
names = []
imports = (base / "Proofs.lean").read_text().splitlines()
for path in modules:
    if f"import Proofs.{path.stem}" not in imports:
        raise SystemExit(f"missing import for {path}")
    text = path.read_text()
    ns, = re.findall(r"^namespace (\S+)$", text, re.M)
    for ident in re.findall(r"^(?:theorem|lemma) (\S+)", text, re.M):
        names.append(f"{ns}.{ident}")

sorts = {"Archive." + n for n in ("Sort35", "Sort36", "Sort49", "Sort100", "Sort100D26")}
native = {"Archive.Cubes.distribution", "Archive.Cubes.dyadicCounts"}
native.update(f"{ns}.{n}" for ns in sorts
              for n in ("size_depth", "noInversion", "valid", "wiring", "conserve", "sorting"))
code = "import Proofs\n" + "".join(f"#print axioms {n}\n" for n in names)
p = subprocess.run(["lake","env","lean","--stdin"], cwd=base,
                   input=code, text=True, capture_output=True)
if p.returncode:
    sys.exit(p.stderr+p.stdout)
pattern = r"'([^']+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])"
found = dict(re.findall(pattern,p.stdout))
if set(found) != set(names):
    sys.exit(f"unexpected audit output: {set(found) ^ set(names)}")
standard = {"propext", "Classical.choice", "Quot.sound"}
for name, deps in found.items():
    extra = set(deps.replace(","," ").split()) - standard
    allowed = {name} if name in native else set()
    ns, _, ident = name.rpartition(".")
    if ns in sorts and ident == "conserve":
        allowed = {f"{ns}.wiring"}
    if ns in sorts and ident == "sorting":
        allowed = {f"{ns}.{n}" for n in ("valid", "noInversion", "wiring")}
    extra = {d.removesuffix("✝") for d in extra}
    if extra != {x+"._native.native_decide.ax_1_1" for x in allowed}:
        sys.exit(f"{name}: unexpected axiom dependencies {extra}")
    if extra:
        print(name, "uses native evaluation")
print(len(names), "checked declarations,", len(names)-len(native), "with standard axioms only")
