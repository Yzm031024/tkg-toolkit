"""Compare history policies on the published ICEWS14 test dates."""

import argparse
import hashlib
import json
from datetime import date
from pathlib import Path

from tkg_toolkit import Event, evaluate

DIGESTS = (
    "e66100f4d1a11198fad0120e3596981494dfe0c3f930211608a10377a7af3a1a",
    "ce4862c7bc517f322b33742909a1e1e893a950b2ce290c6e14348611736ed9a2",
    "7ecf0f159445aadacddd03198a8aa363c9b803671ae7f38edd32ee5520a925f6",
)


def load(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected split or revision: {path}")
    events = []
    for row in data.decode().splitlines():
        head, relation, tail, day = row.split("\t")
        events.append(Event(head, relation, tail, date.fromisoformat(day).toordinal()))
    return events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for split in ("train", "valid", "test"):
        parser.add_argument(split, type=Path)
    args = parser.parse_args()
    train, valid, test = [load(path, digest) for path, digest in
                          zip((args.train, args.valid, args.test), DIGESTS)]
    history = train + valid
    vocabulary = {entity for e in history for entity in (e.head, e.tail)}
    eligible = [e for e in test if e.head in vocabulary and e.tail in vocabulary]
    print(json.dumps({
        "input_sha256": DIGESTS, "test_rows": len(test),
        "excluded_rows": len(test) - len(eligible),
        "online": evaluate(history, eligible),
        "frozen": evaluate(history, eligible, online=False),
    }, indent=2))


if __name__ == "__main__":
    main()
