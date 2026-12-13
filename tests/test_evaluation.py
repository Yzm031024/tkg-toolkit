import random
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tkg_toolkit import Event, evaluate
from tkg_toolkit.cli import read_split


class EvaluationTests(unittest.TestCase):
    train = [Event("a", "r", "b", 0), Event("b", "s", "c", 0)]

    def test_reference_enumeration(self):
        rng = random.Random(41)
        nodes = "abc"
        for online in (False, True):
            test = {Event(rng.choice(nodes), "r", rng.choice(nodes), rng.randrange(1, 5))
                    for _ in range(32)}
            history = self.train.copy()
            reciprocal = 0
            for time in sorted({e.time for e in test}):
                batch = [e for e in test if e.time == time]
                for e in batch:
                    scores = {t: sum(f[:3] == (e.head, e.relation, t) for f in history)
                              for t in nodes}
                    others = [scores[t] for t in nodes if
                              Event(e.head, e.relation, t, time) not in batch]
                    rank = 1 + sum(s > scores[e.tail] for s in others)
                    rank += sum(s == scores[e.tail] for s in others) / 2
                    reciprocal += 1 / rank
                if online:
                    history.extend(batch)
            self.assertAlmostEqual(evaluate(self.train, test, online=online)["mrr"],
                                   reciprocal / len(test))

    def test_history_and_duplicates(self):
        a = Event("a", "r", "c", 1)
        test = [a, a, a._replace(time=2)]
        self.assertEqual(evaluate(self.train, test)["previously_seen"], 1)
        self.assertEqual(evaluate(self.train, test, online=False)["previously_seen"], 0)
        self.assertEqual(evaluate(self.train, test)["queries"], 2)

    def test_invalid_splits(self):
        for test in ([], self.train, [Event("a", "r", "new", 1)]):
            with self.assertRaises(ValueError):
                evaluate(self.train, test)

    def test_invalid_input_location(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "bad.tsv"
            path.write_bytes(b"a\tr\tb\t1\ninvalid\n")
            with self.assertRaisesRegex(ValueError, "bad.tsv:2"):
                read_split(path)
