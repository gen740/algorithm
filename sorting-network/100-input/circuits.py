"""Read the original 100-wire circuits in their published gate order."""
import json
import lzma
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(depth):
    if depth == 28:
        data = lzma.decompress((ROOT / 'Sort_100_1025_28.u32le.xz').read_bytes())
        return list(struct.iter_unpack('<II', data))
    if depth != 26:
        raise ValueError(depth)
    obj = json.loads((ROOT / 'Sort_100_1029_26.json').read_text())
    if (obj['N'], obj['L'], obj['D']) != (100, 1029, 26):
        raise ValueError("incorrect metadata")
    return list(map(tuple, obj['nw']))
