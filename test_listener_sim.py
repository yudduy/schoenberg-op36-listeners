import csv
import math
import random
from pathlib import Path

import pytest

from listener_sim import MODELS, P0, STIMULI, Settings, learners, motif, pri, row_forms, tonal_data


@pytest.mark.parametrize("model", range(len(MODELS)), ids=MODELS)
def test_predictive_distributions(model):
    predict = learners(Settings())[model]
    random_notes = random.Random(42).choices(range(12), k=36)
    for sequence in (motif(), pri(P0), random_notes, tonal_data()[1]):
        for distribution in (d for _, d in zip(sequence, predict(sequence), strict=True)):
            assert len(distribution) == 12
            assert all(p > 0 for p in distribution)
            assert math.isclose(math.fsum(distribution), 1, rel_tol=0, abs_tol=1e-9)


def test_prime_row_matches_hall():
    # Hall (1975), https://doi.org/10.2307/832550, spells the eighth pitch D-flat.
    chromatic_scale = "C Db D Eb E F F# G Ab A Bb B".split()
    assert P0 == tuple(chromatic_scale.index(n) for n in "A Bb Eb B E F# C Db G Ab D F".split())


def test_prime_row_has_48_distinct_forms():
    assert len(set(row_forms(P0))) == 48


def test_results_grid():
    with Path(__file__).with_name("results.csv").open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    assert [(int(r["model_number"]), r["model"], r["stimulus"]) for r in rows] == [
        (i, model, stimulus)
        for i, model in enumerate(MODELS, start=1)
        for stimulus in STIMULI
    ]
