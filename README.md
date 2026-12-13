# tkg-toolkit

Evaluate how far historical event frequency alone can predict a future tail entity. Use this CPU-only reference alongside a learned forecaster to check the effect of history updates, simultaneous answers and score ties.

## Quick start

From a checkout, use Python 3.10 or later in a virtual environment. The installed toolkit has no runtime dependencies.

```sh
git clone --branch v0.1.1 https://github.com/Yzm031024/tkg-toolkit.git
cd tkg-toolkit
python -m pip install .
tkg-eval examples/train.tsv examples/test.tsv
tkg-eval examples/train.tsv examples/test.tsv --frozen
```

Input is UTF-8 TSV without a header. Supply head, relation, tail and integer timestamp in that order. Rows may arrive out of order. The JSON report includes raw input hashes, duplicate counts, package version and history policy. The two example queries yield MRR 0.5333333333333333 online and 0.4 frozen.

The online example observes the first test timestamp before predicting the second. Comparing both reports shows how much access to recent events changes the result with identical queries and candidates. The [ICEWS14 comparison](#icews14-test-period-comparison) runs this control on real data.

See the [roadmap](ROADMAP.md) for planned checks and [citation metadata](CITATION.cff) for research use.

## Evaluation protocol and API

```python
from tkg_toolkit import Event, evaluate

train = [Event("A", "visits", "B", 1)]
test = [Event("A", "visits", "A", 2)]
metrics = evaluate(train, test, online=False)
```

`Event(head, relation, tail, time)` accepts three string identifiers and an integer. `evaluate(train, test, *, online=True)` consumes iterables of Event. Both splits must be nonempty, training must end before testing, and test heads and tails must occur in training. Violations raise ValueError. Unseen relations are allowed. Identical quadruples count once in each split.

For each query, rank all training entities by the number of prior timestamps at which the triple occurred. Filter other true tails for the same head, relation and timestamp. A target's rank equals one plus the number of higher-scoring remaining candidates plus half the number of other tied candidates. Online evaluation updates history after scoring the entire timestamp. Frozen history uses training events throughout.

The returned dictionary contains unique test fact count (`queries`), candidate vocabulary size (`entities`), mean reciprocal midrank (`mrr`), fraction with midrank at most ten (`hits_at_10`), and count of test facts with positive historical score (`previously_seen`). Supply the complete set of known answers for each evaluated timestamp to get complete filtering.

## Reproduce a real-data slice

Download [TLogic's ICEWS14 training file at the pinned revision](https://raw.githubusercontent.com/liu-yushan/TLogic/9f6ffa3cc5c112226dc2537983b6bb33d4ef295e/data/icews14/train.txt) and run `python examples/icews14_slice.py PATH_TO_TRAIN_TXT`. The script verifies the file digest, trains on January 1–7 and evaluates January 8, 2014. It reports the number of rows excluded because an endpoint had no training history. This diagnostic uses a custom split and full training vocabulary. Published leaderboard scores use their own splits and candidate protocols.

## Research context and project layout

[TGB 2.0](https://arxiv.org/abs/2406.09639) studies realistic, reproducible forecasting benchmarks. [TKG-Forecasting-Evaluation](https://github.com/nec-research/TKG-Forecasting-Evaluation) compares methods across datasets. This package focuses on a small, inspectable reference for one baseline and one explicit candidate policy.

The library in `tkg_toolkit/evaluation.py` uses sparse per-query score counts, including an implicit zero-score bucket. Data and history must fit in RAM. File parsing and experiment reports live in `tkg_toolkit/cli.py`. Runnable inputs are under `examples/` and the enumeration-based correctness check is under `tests/`. See [contributing](CONTRIBUTING.md) and [release history](CHANGELOG.md). MIT licensed.

### ICEWS14 test-period comparison

Download train.txt, valid.txt and test.txt from the [pinned TLogic dataset directory](https://github.com/liu-yushan/TLogic/tree/9f6ffa3cc5c112226dc2537983b6bb33d4ef295e/data/icews14). Run:

```sh
python examples/icews14_test.py train.txt valid.txt test.txt
```

Both runs initialize frequency counts and the candidate vocabulary from training and validation. Of 13,222 test rows, 672 have unseen endpoints. We evaluate 12,550 eligible facts against 6,710 entities. Online updates occur only after the entire timestamp and include eligible facts only.

| History | Filtered tail MRR | Hits@10 | Previously observed facts |
| --- | ---: | ---: | ---: |
| Frozen | 0.319061 | 0.423984 | 5,737 |
| Online | 0.366805 | 0.497052 | 6,809 |

This comparison isolates access to past test observations under a fixed transductive vocabulary. Cross-paper comparisons require matching the history policy, candidate set, prediction direction and filtering rules.
