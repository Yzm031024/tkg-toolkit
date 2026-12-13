"""Measure tail recurrence on January 8 after one week of ICEWS14 history."""

import hashlib
import json
import sys
from datetime import date
from pathlib import Path

from tkg_toolkit import Event, evaluate

EXPECTED = "e66100f4d1a11198fad0120e3596981494dfe0c3f930211608a10377a7af3a1a"


def main(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != EXPECTED:
        raise SystemExit("Unexpected ICEWS14 file. Check the revision and line endings.")
    train, held_out = [], []
    for row in data.decode().splitlines():
        h, r, t, day = row.split("\t")
        if day <= "2014-01-08":
            event = Event(h, r, t, date.fromisoformat(day).toordinal())
            (held_out if day == "2014-01-08" else train).append(event)
    vocab = {node for e in train for node in (e.head, e.tail)}
    test = [e for e in held_out if e.head in vocab and e.tail in vocab]
    print(json.dumps({"excluded_rows": len(held_out) - len(test), "sha256": EXPECTED,
                      **evaluate(train, test, online=False)}, sort_keys=True))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
