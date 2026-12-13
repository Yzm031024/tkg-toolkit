# Contributing

Use Python 3.10+ and a virtual environment. Install with `python -m pip install -e .`, then run `python -m unittest discover -s tests -v` and both CLI examples in the README.

For evaluation changes, include a small hand-checkable graph, describe candidate and history policies, and check ranks against explicit candidate enumeration. For data issues, include the input schema, checksum and a shareable minimal example. Keep proprietary data and credentials out of issues and fixtures.

Open a focused pull request with the protocol impact and test commands. Maintainers update the changelog and pyproject version together, run CI, then tag the accepted commit as vMAJOR.MINOR.PATCH. Treat changes to default ranking semantics as breaking changes and document how to reproduce earlier results.
