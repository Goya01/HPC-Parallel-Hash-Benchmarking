
import hashlib
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

tests = [
    (
        "SHA-256",
        hashlib.sha256(b"abc").hexdigest(),
        "ba7816bf8f01cfea414140de5dae2223"
        "b00361a396177a9cb410ff61f20015ad"
    ),
    (
        "PBKDF2-HMAC-SHA256",
        hashlib.pbkdf2_hmac(
            "sha256",
            b"password",
            b"salt",
            1,
            dklen=32
        ).hex(),
        "120fb6cffcf8b32c43e7225256c4f837"
        "a86548c92ccc35480805987cb70be17b"
    ),
    (
        "scrypt",
        hashlib.scrypt(
            b"",
            salt=b"",
            n=16,
            r=1,
            p=1,
            dklen=64
        ).hex(),
        "77d6576238657b203b19ca42c18a0497"
        "f16b4844e3074ae8dfdffa3fede21442"
        "fcd0069ded0948f8326a753a0fc81f17"
        "e8d3e0fb2e0d3628cf35e20c38d18906"
    )
]

rows = []

for algorithm, actual, expected in tests:
    passed = actual == expected

    rows.append([
        algorithm,
        expected,
        actual,
        passed
    ])

    print(
        f"{algorithm:22s}: "
        f"{'PASS' if passed else 'FAIL'}"
    )

with open(
    RESULTS / "crypto_validation.csv",
    "w",
    newline=""
) as f:
    writer = csv.writer(f)

    writer.writerow([
        "algorithm",
        "expected_output",
        "actual_output",
        "passed"
    ])

    writer.writerows(rows)

assert all(row[-1] for row in rows)

print("All cryptographic validation tests passed.")
