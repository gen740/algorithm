"""Run each note in its own interpreter with assertions enabled."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
for path in sorted(root.glob('*/*/check.py')):
    print(path.relative_to(root), flush=True)
    subprocess.run([sys.executable, '-E', '-B', '-S', str(path)], check=True)
