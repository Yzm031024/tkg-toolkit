"""Deterministic tail forecasting with timestamp-local filtering."""

from collections import Counter, defaultdict
from itertools import groupby
from typing import NamedTuple


class Event(NamedTuple):
    head: str
    relation: str
    tail: str
    time: int


def evaluate(train, test, *, online=True):
    """Evaluate unique test facts against a fixed, training-only entity vocabulary."""
    train, test = set(train), set(test)
    if not train or not test:
        raise ValueError("both splits must contain events")
    if max(e.time for e in train) >= min(e.time for e in test):
        raise ValueError("training must end strictly before testing starts")
    entities = {node for e in train for node in (e.head, e.tail)}
    if any(e.head not in entities or e.tail not in entities for e in test):
        raise ValueError("test contains entities outside the training vocabulary")
    history = defaultdict(Counter)
    for e in train:
        history[e.head, e.relation][e.tail] += 1
    reciprocal = hits = repeated = 0
    for _, batch in groupby(sorted(test, key=lambda e: (e.time, e.head, e.relation, e.tail)),
                            key=lambda e: e.time):
        answers = defaultdict(set)
        for e in batch:
            answers[e.head, e.relation].add(e.tail)
        for key, targets in answers.items():
            scores = history[key]
            # 每个查询共享同一张候选分数直方图，保留零分实体。
            counts = Counter(scores.values())
            counts[0] += len(entities) - len(scores)
            counts.subtract(scores[t] for t in targets)
            greater = {}
            above = 0
            for score in sorted(counts, reverse=True):
                greater[score] = above
                above += counts[score]
            for target in sorted(targets):
                score = scores[target]
                rank = 1 + greater[score] + counts[score] / 2
                reciprocal += 1 / rank
                hits += rank <= 10
                repeated += score > 0
        if online:
            for key, targets in answers.items():
                history[key].update(targets)
    return {"queries": len(test), "entities": len(entities), "mrr": reciprocal / len(test),
            "hits_at_10": hits / len(test), "previously_seen": repeated}
