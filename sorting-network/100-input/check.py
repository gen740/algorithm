import lzma
import struct
from rup import ROOT, prove, require

data = lzma.decompress((ROOT / 'Sort_100_1025_28.u32le.xz').read_bytes())
gates = list(struct.iter_unpack('<II', data))
levels = [0] * 100
for a, b in gates:
    require(a < b < 100, "invalid wires")
    levels[a] = levels[b] = 1 + max(levels[a], levels[b])
require((len(gates), max(levels)) == (1025, 28), "wrong size or depth")
print("100 inputs, 1025 comparators, depth 28, LRAT derivations", prove(100, gates))
