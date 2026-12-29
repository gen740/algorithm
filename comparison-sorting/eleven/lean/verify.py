# SPDX-License-Identifier: Apache-2.0
"""Rebuild the comparison-tree proofs in a clean, isolated temporary directory."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

SRC = Path(__file__).resolve().parent
TREE = SRC.parent
LEAN = SRC.parents[2] / 'lean' / 'lean-toolchain'
EXPECTED = '4.35.0'
OPTIONS = ['-j1', '-DElab.async=false', '-s', '65536']


def run(*argv, expected=0, capture=False):
    r = subprocess.run([str(a) for a in argv], text=True, stdout=subprocess.PIPE if capture else None)
    if capture:
        print(r.stdout, end='', flush=True)
    if r.returncode != expected:
        raise SystemExit(f'{argv[0]} returned {r.returncode}, expected {expected}')
    return r.stdout


def compile_module(name, generate_c=False):
    c = ['-c', name+'.c'] if generate_c else []
    run('lean', *OPTIONS, '-o', name+'.olean', *c, name+'.lean')


def audit(log, names, native=()):
    std = {'propext', 'Classical.choice', 'Quot.sound'}
    for name in names:
        m = re.search(r"'Eleven\." + name + r"' depends on axioms: \[([^\]]+)\]", log)
        if m is None:
            raise SystemExit(f'no dependency report for {name}')
        extra = {dep.strip() for dep in m.group(1).split(',')} - std
        if name in native:
            if extra == {'replay11._native.native_decide.ax_1_1'}:
                continue
            raise SystemExit(f'wrong native trust boundary for {name}: {extra}')
        if extra:
            raise SystemExit(f'unexpected dependencies for {name}: {extra}')


def cpp_tools():
    cxx = os.environ.get('CXX', 'c++')
    for src, dst in ((TREE/'exact.cpp', 'exact'), (SRC/'emit.cpp', 'expand')):
        run(cxx, '-std=c++20', '-O3', src, '-o', dst)


def small_tests():
    # Eight keys have a positive excess above the unconstrained binary-tree bound.
    run('./exact', 8, 100000, 16, 'small.hex', 'small.hints')
    run('./expand', 8, 16, 'small.hints', 'small.bin')
    args = [8, 40320, 16, 620160]
    run('./replay', 'small.bin', *args)
    data = bytearray(Path('small.bin').read_bytes())
    pos = 0
    while pos + 28 + 32*data[pos+27] < len(data):
        pos += 28 + 32*data[pos+27]
    def reject(b):
        Path('bad.bin').write_bytes(b)
        run('./replay', 'bad.bin', *args, expected=1)
    reject(data[:-1])
    wrong = data.copy()
    wrong[pos+22:pos+26] = (620161).to_bytes(4, 'little')
    reject(wrong)
    wrong = data.copy()
    wrong[pos+28:pos+32] = (0xffffffff).to_bytes(4, 'little')
    reject(wrong)
    wrong = data.copy()
    wrong[pos+32:pos+38] = bytes(6)
    reject(wrong)
    print('Negative tests passed', flush=True)


def main(full):
    tool = LEAN.read_text().strip() if LEAN.exists() else 'leanprover/lean4:v'+EXPECTED
    bindir = Path.home()/'.elan'/'toolchains'/tool.replace('/', '--').replace(':', '---')/'bin'
    if (bindir/'lean').exists():
        os.environ['PATH'] = str(bindir) + os.pathsep + os.environ['PATH']
    os.environ['LEAN_PATH'] = str(Path.cwd())
    if 'version '+EXPECTED+',' not in run('lean', '--version', capture=True):
        raise SystemExit('expected Lean '+EXPECTED)
    for name in ('Eleven','Execution','Orders','Bounds','Lower','Checker','Encoding','Results','Semantics','Run'):
        shutil.copyfile(SRC/(name+'.lean'), name+'.lean')
    modules = ('Eleven','Bounds','Lower','Checker','Encoding')
    for name in modules:
        compile_module(name, True)
    for name in ('Orders','Execution'):
        compile_module(name)
    run(sys.executable, '-BS', SRC/'emit.py', TREE/'programs')
    compile_module('Witnesses')
    compile_module('Results')
    compile_module('Semantics')
    proofs = ('fast','short','allOrders','bestWorst','separation','result_sound','verified',
              'returns','correct','sumPaths','maxPaths','actualMax','actualSum','extend')
    Path('Audit.lean').write_text('import Semantics\nimport Encoding\n' +
        ''.join(f'#print axioms Eleven.{n}\n' for n in proofs))
    audit(run('lean', *OPTIONS, 'Audit.lean', capture=True), proofs)
    print('All kernel checks passed', flush=True)
    cpp_tools()
    compile_module('Run', True)
    sources = [m+'.c' for m in modules]
    run('leanc', '-O3', 'Run.c', *sources, '-o', 'replay')
    small_tests()
    if not full:
        return
    # A failed search at excess 627200 produces the lower-bound hints.
    run('./exact', 11, 627200, 26, 'unused.hex', 'large.hints', expected=1)
    run('./expand', 11, 26, 'large.hints', 'large.bin')
    with open('large.bin','rb') as f:
        digest = hashlib.sha256()
        for block in iter(lambda: f.read(2**20), b''):
            digest.update(block)
        print('Untrusted input SHA-256', digest.hexdigest(), flush=True)
    run(sys.executable, '-BS', SRC/'pack.py', 'large.bin')
    with open('Evidence.lean', 'a') as f:
        f.write((SRC/'Conclusion.lean.in').read_text())
    lib = 'Check.dylib' if sys.platform == 'darwin' else 'Check.so'
    run('leanc', '-O3', '-DLEAN_EXPORTING', '-shared', *sources, '-o', lib)
    print('Checking the 11-key certificate with native_decide', flush=True)
    log = run('lean', '-j1', '-M', '12000', '-s', '65536',
              '--plugin=./'+lib+'=initialize_Encoding', Path.cwd()/'Evidence.lean', capture=True)
    end = ('minConstrained','strictGap','knuth11','knuthAll')
    audit(log, ('allOrders','fast','bestWorst','result_sound',*end), end)
    print('Verified Eleven.knuth11 with a single native evaluation', flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--full', action='store_true', help='also verify the 11-key lower bound')
    options = cli.parse_args()
    original = Path.cwd()
    with TemporaryDirectory(prefix='eleven-lean-') as tmp:
        try:
            os.chdir(tmp)
            main(options.full)
        finally:
            os.chdir(original)
