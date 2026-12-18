"""Audit trusted local exercise code. Temporary folders are not a sandbox."""
import argparse
from hashlib import sha256
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
DEFAULT = HERE if (HERE / 'verify.py').exists() else HERE.parent
HASHES = {
    'verify.py': '32c5212ff82c0dc185a2ed9f55e3e9303d03659298caeeb43e7f8741884f33a5',
    'starter.py': '600f54b6cb7f7a5abf194c64e4449b8a3b1647f88cdb490d8b45782d83ebfd49',
    'ticket.py': '3d6ce0abf9d61cff0e27c13ae2a4f52cdba2c13eaf14aa884108616ffdbd1689',
}
# The first two and first three entries respectively are the only valid values.
PROBE = '''
import json
from starter import decide

repairs = json.loads('[false,true,null,0,1,-1,0.0,1.0,"","false","true",[],[true],{},{"x":1}]')
tests = json.loads('["pending","fail","pass",null,false,true,0,1,1.0,"","PASS","pass "," fail","unknown",[],["pass"],{},{"x":"pass"}]')
expected = (("REPAIR", "REPAIR", "REPAIR"), ("RETEST", "REWORK", "CLOSE"))
valid = invalid = 0
for i, done in enumerate(repairs):
    for j, test in enumerate(tests):
        if i < 2 and j < 3:
            want = expected[i][j]
            valid += 1
        else:
            want = "INVALID"
            invalid += 1
        got = decide(done, test)
        if got != want:
            raise SystemExit(f"{done!r}, {test!r}: got {got!r}, expected {want}")
print(f"JSON sample grid passed: {valid} valid, {invalid} invalid (overlaps verify.py)")
'''


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def digest(data):
    return sha256(data.replace(b'\r\n', b'\n')).hexdigest()


def run(folder, *args):
    result = subprocess.run([sys.executable, '-E', '-S', '-B', *args], cwd=folder,
                            capture_output=True, text=True, timeout=30)
    print('python -E -S -B', *args, '| exit', result.returncode)
    require(not result.stderr, result.stderr)
    return result.returncode, result.stdout.splitlines()


def audit():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=DEFAULT, help='exercise directory or v0.2 ZIP')
    parser.add_argument('--builder', type=Path, help='reviewed candidate file, defaults to ticket.py')
    args = parser.parse_args()
    names = [*HASHES, 'replay.py']
    if args.source.is_dir():
        files = {name: (args.source / name).read_bytes() for name in names}
    else:
        with ZipFile(args.source) as archive:
            files = {name: archive.read('repair-handoff/' + name) for name in names}
    print(platform.python_implementation(), platform.python_version(), platform.system(), platform.machine())
    print('Source type:', 'directory' if args.source.is_dir() else 'ZIP')
    for name, data in files.items():
        print(name, 'SHA-256 (LF)', digest(data))
        if name in HASHES:
            require(digest(data) == HASHES[name], name + ' differs from v0.2')
    candidate = args.builder.read_bytes() if args.builder else files['ticket.py']
    print('Candidate:', 'builder' if args.builder else 'ticket.py', 'SHA-256 (LF)', digest(candidate))
    original = files['starter.py']
    for label, data, bad in [('original', original, True), ('candidate', candidate, False),
                             ('restored', original, True)]:
        print(label)
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / 'verify.py').write_bytes(files['verify.py'])
            (folder / 'starter.py').write_bytes(data)
            code, rows = run(folder, 'verify.py', 'starter')
            print(*rows, sep='\n')
            require(code == int(bad) and len(rows) == 11, 'Unexpected status or row count')
            require(rows[-1] == ('9/10' if bad else '10/10'), 'Unexpected score')
            for i, row in enumerate(rows[:-1], 1):
                state = 'FAIL' if bad and i == 5 else 'PASS'
                require(row.startswith(f'{i:02} {state} '), row)
            require(rows[4].endswith("True, 'fail' -> " + ('CLOSE' if bad else 'REWORK') +
                                     ' (expected REWORK)'), 'Unexpected case 05')
            require(rows[5].endswith("True, 'pass' -> CLOSE (expected CLOSE)"), 'Unexpected case 06')
            if not bad:
                (folder / 'probe.py').write_text(PROBE, encoding='utf-8')
                status, output = run(folder, 'probe.py')
                print(*output, sep='\n')
                require(status == 0 and len(output) == 1, 'JSON probe failed')
            require((folder / 'verify.py').read_bytes() == files['verify.py'], 'Tests changed')
            require((folder / 'starter.py').read_bytes() == data, 'Target changed')
    print('Candidate matches ticket.py (LF):', digest(candidate) == digest(files['ticket.py']))
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name, data in files.items():
            (folder / name).write_bytes(data)
        status, output = run(folder, 'replay.py')
        exits = [line for line in output if line.startswith('exit ')]
        print('Reference replay child statuses:', ', '.join(exits))
        require(status == 0 and exits == ['exit 1', 'exit 0', 'exit 1', 'exit 1']
                and output[-1] == 'All four outcomes reproduced.', 'Unexpected replay')
    print('Audit passed.')


if __name__ == '__main__':
    audit()
