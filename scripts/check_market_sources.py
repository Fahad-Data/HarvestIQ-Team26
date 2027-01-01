"""Verify the original public files before the November price check.

Run python scripts/check_market_sources.py LASALGAON.csv PIMPALGAON.csv
Read-only. Never prints rows, file paths or prices. A matching digest verifies
file identity against the team note, not the accuracy of a market join.
"""
import hashlib
import sys
from pathlib import Path

# Reference digests from the 28 December source note in Team 26 PR 14.
EXPECTED = {
    "Lasalgaon": "4d4a8e616fabc1ccec0a98cc44aa66b4df8360fbcd2f340d7b5bc32367e7177b",
    "Pimpalgaon Baswant": "8d9001fc828db4aeec46da561ea75ea7973b06e731c135593cfd8266f8cf7126",
}


def check(path, expected):
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest() == expected


def main(paths):
    if len(paths) != len(EXPECTED):
        print("Provide the two original CSVs in Lasalgaon, Pimpalgaon Baswant order.")
        return 2
    ok = True
    for path, (market, expected) in zip(paths, EXPECTED.items()):
        try:
            matched = check(path, expected)
        except OSError:
            print(market, "unavailable")
            ok = False
            continue
        print(market, "digest matched" if matched else "digest mismatch")
        ok = ok and matched
    if ok:
        print("Both sources identified. November join verification is still required.")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
