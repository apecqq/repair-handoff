"""Offline acceptance check. A mismatch exits with status 1."""
import argparse
import importlib

CASES = (
    (False, "pending", "REPAIR"),
    (False, "pass", "REPAIR"),
    (False, "fail", "REPAIR"),
    (True, "pending", "RETEST"),
    (True, "fail", "REWORK"),
    (True, "pass", "CLOSE"),
    (True, "unknown", "INVALID"),
    ("false", "pass", "INVALID"),
    (1, "pass", "INVALID"),
    (False, None, "INVALID"),
)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("target", choices=("starter", "ticket"))
    decide = importlib.import_module(parser.parse_args().target).decide
    passed = 0
    for i, (done, result, expected) in enumerate(CASES, 1):
        actual = decide(done, result)
        ok = actual == expected
        passed += ok
        print(f"{i:02} {'PASS' if ok else 'FAIL'} {done!r}, {result!r} -> {actual} (expected {expected})")
    print(f"{passed}/{len(CASES)}")
    return int(passed != len(CASES))

if __name__ == "__main__":
    raise SystemExit(main())
