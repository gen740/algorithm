"""Read untrusted integer witnesses as data. Check every row and column triple."""

from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cert import certificates, donor, edit, projection, local

solutions = certificates()
for rows in solutions:
    for masks in (rows, [sum((x >> j & 1) << i for i, x in enumerate(rows)) for j in range(24)]):
        common = max((x & y & z).bit_count() for x, y, z in combinations(masks, 3))
        if common != 2 or sum(x.bit_count() for x in masks) != 212:
            raise ValueError("wrong incidence counts")
    print("21 x 24, 212 entries, sorted row weights", sorted(x.bit_count() for x in rows))
if len(sys.argv) == 2:
    src = donor(sys.argv[1])
    options = list(projection(src))
    if (
        not all(local(x) for x in options)
        or len(options) != 72
        or sorted(edit(src)) not in solutions
    ):
        raise ValueError("derivation")
    print("Checked 72 restrictions at 211 and the construction starting from 209.")
