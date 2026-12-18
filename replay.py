"""Run trusted local exercise files in fresh directories. No security sandbox."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib, platform, subprocess, sys, difflib

base = Path(__file__).resolve().parent
def check(condition, message):
    if not condition:
        raise SystemExit(message)

def source(name, expected):
    data = (base / name).read_bytes().replace(b'\r\n', b'\n')
    digest = hashlib.sha256(data).hexdigest()
    check(digest == expected, name + ' differs from v0.1')
    print(name, digest)
    return data

print(platform.python_implementation(), platform.python_version(), platform.system(), platform.machine())
tests = source('verify.py','32c5212ff82c0dc185a2ed9f55e3e9303d03659298caeeb43e7f8741884f33a5')
old = source('starter.py','600f54b6cb7f7a5abf194c64e4449b8a3b1647f88cdb490d8b45782d83ebfd49')
fixed = old.replace(b'if retest else', b'if retest == "pass" else')
check(fixed == (base/'ticket.py').read_bytes().replace(b'\r\n',b'\n'), 'Reference mismatch')
print(''.join(difflib.unified_diff(old.decode().splitlines(True), fixed.decode().splitlines(True), 'starter.py', 'fixed/starter.py')))
for label, data, failures in [
    ('original',old,['05']), ('patched',fixed,[]), ('restored',old,['05']),
    ('never close',fixed.replace(b'"CLOSE"',b'"REWORK"'),['06'])]:
    with TemporaryDirectory() as folder:
        path = Path(folder)
        (path/'verify.py').write_bytes(tests)
        (path/'starter.py').write_bytes(data)
        result = subprocess.run([sys.executable,'-E','-S','-B','verify.py','starter'],
                                cwd=path, capture_output=True,text=True, timeout=10)
        print(label, '| python -E -S -B verify.py starter')
        print(result.stdout, end='')
        print('exit',result.returncode)
        rows = result.stdout.splitlines()
        check(result.returncode == int(bool(failures)) and len(rows)==11, result.stderr or 'Unexpected exit or row count')
        check(rows[-1] == f'{10-len(failures)}/10', 'Unexpected total')
        for number, row in enumerate(rows[:-1],1):
            key = f'{number:02}'
            check(row.startswith(key + (' FAIL ' if key in failures else ' PASS ')),row)
        check((path/'verify.py').read_bytes()==tests, 'Test file changed')
print('All four outcomes reproduced.')
