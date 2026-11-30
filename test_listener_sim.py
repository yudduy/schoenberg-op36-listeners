import csv
import math
import random
from copy import deepcopy
from pathlib import Path

import pytest

from listener_sim import (
    CHANCE, MODELS, P0, PITCHES, STIMULI, Settings, idyom_predictions, learners,
    measure, motif, pretrained_idyom, pri, row_forms, tonal_data,
)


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


def test_idyom_raw_probability_mass():
    model = pretrained_idyom(Settings().order)
    for context in ([], list(P0[:1]), list(P0[:2]), list(P0[:3]), list(motif()[:4]), list(tonal_data()[0][0][:3])):
        total = math.fsum(model.mergeProbasPPM(context, pitch) for pitch in PITCHES)
        assert math.isclose(total, 1, rel_tol=0, abs_tol=1e-9), (context, total)


def test_idyom_order_zero_count_accepts_both_symbol_types(monkeypatch):
    model = deepcopy(pretrained_idyom(Settings().order))
    count = model.modelOrder0.getCount
    observed = []

    def count_used_by_ppm(symbol):
        result = count(symbol)
        observed.append(result)
        return result

    monkeypatch.setattr(model.modelOrder0, "getCount", count_used_by_ppm)
    pitch = P0[0]
    for symbol in (str(pitch), pitch):
        model.mergeProbasPPM([], symbol)
    assert observed == [count(pitch)] * 2
    assert observed[0] > 0


def test_idyom_one_observation_changes_next_prediction():
    order = Settings().order
    first = P0[0]
    model = pretrained_idyom(order)
    without_update = [model.mergeProbasPPM([first], pitch) for pitch in PITCHES]
    _, after_update = idyom_predictions(P0[:2], order)
    assert after_update[first] > without_update[first]


def test_idyom_tonal_check_beats_uniform_guessing():
    assert measure(learners(Settings())[2], tonal_data()[1]) < CHANCE


def test_tonal_data_counts_tied_notes_once():
    chorales, excerpt = tonal_data()
    assert sum(map(len, chorales)) == 1915
    assert excerpt[:2] == (5, 7)  # The opening tied F is a single note before G.


def test_row_rules_use_uniform_after_an_invalid_first_row():
    invalid = tuple(PITCHES)[:-1] + (0,)
    seq = invalid + (1, 2)
    assert list(learners(Settings())[3](seq))[-1] == [1 / len(PITCHES)] * len(PITCHES)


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
