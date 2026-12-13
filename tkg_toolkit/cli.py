"""Read four-column TSV files and emit a reproducible JSON report."""

import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

from .evaluation import Event, evaluate


def read_split(path):
    digest = hashlib.sha256()
    events = []
    with path.open("rb") as stream:
        for line_number, raw in enumerate(stream, 1):
            digest.update(raw)
            try:
                h, r, t, time = raw.decode("utf-8").rstrip("\r\n").split("\t")
                if not all((h, r, t)):
                    raise ValueError("empty identifier")
                events.append(Event(h, r, t, int(time)))
            except ValueError as exc:
                raise ValueError(f"{path}:{line_number}: {exc}") from exc
    return events, {"sha256": digest.hexdigest(), "rows": len(events),
                    "duplicates": len(events) - len(set(events))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("train", type=Path)
    parser.add_argument("test", type=Path)
    parser.add_argument("--frozen", action="store_true", help="use training history only")
    args = parser.parse_args()
    try:
        train, tr = read_split(args.train)
        test, te = read_split(args.test)
        metrics = evaluate(train, test, online=not args.frozen)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps({"version": version("tkg-toolkit"), "train": tr, "test": te,
                      "history": "frozen" if args.frozen else "online", **metrics}, sort_keys=True))
