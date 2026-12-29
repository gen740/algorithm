# SPDX-License-Identifier: Apache-2.0
"""Encode verifier input as ordinary string literals, with no IO in the theorem."""
import base64
from pathlib import Path
import sys

def pack(path, out):
    # Divisible by three so that only the final block can be padded.
    chunk = 3 * 2**21
    root = Path('chunks')
    root.mkdir(exist_ok=True)
    read = 0
    with path.open('rb') as src:
        while data := src.read(chunk):
            fn = root / f'block{read:04}.txt'
            fn.write_bytes(base64.b64encode(data))
            read += 1
    print('import Encoding\nimport Semantics\nnamespace Eleven\nset_option maxRecDepth 8192', file=out)
    print('def evidence : ByteArray := unpack',path.stat().st_size,'[', file=out)
    print(',\n'.join(f'  include_str "chunks/block{i:04}.txt"' for i in range(read)),file=out)
    print('  ]\nend Eleven',file=out)

if __name__ == '__main__':
    with Path('Evidence.lean').open('w') as out:
        pack(Path(sys.argv[1]),out)
