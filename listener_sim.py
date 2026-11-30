"""Four model listeners predict pitch classes in 36-note sequences."""

import argparse
import csv
import hashlib
import inspect
import math
import random
import sys
from copy import deepcopy
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path
from tempfile import NamedTemporaryFile
from textwrap import dedent
from urllib.request import urlopen

import numpy as np

PITCHES = range(12)
ROW_LENGTH = len(PITCHES)
SEQUENCE_LENGTH = 3 * ROW_LENGTH
CHANCE = math.log2(ROW_LENGTH)
P0 = (9, 10, 3, 11, 4, 6, 0, 1, 7, 8, 2, 5)
MODELS = ("Interval counter", "Short memory", "IDyOM-style listener", "Row-rule model")
STIMULI = ("Repeated motif", "Op. 36 row", "Random rows", "Random notes", "Tonal check")
FIELDS = (
    "model_number", "model", "stimulus", "n_sequences", "mean_bits", "p5_bits",
    "p95_bits", "op36_percentile_among_random_rows",
)


@dataclass(frozen=True)
class Settings:
    a: float = 0.5
    beta: float = 1.0
    eps: float = 0.02
    prior_serial: float = 0.5
    fresh_w: float = 0.2
    order: int = 3
    seed: int = 7


ALTERNATIVES = {
    "a": (0.25, 1.0),
    "beta": (0.5, 2.0),
    "eps": (0.01, 0.05),
    "prior_serial": (0.25, 0.75),
    "fresh_w": (0.1, 0.4),
    "order": (2, 4),
    "seed": (1, 2),
}


def pri(row):
    row = tuple(row)
    return row + row[::-1] + tuple((2 * row[0] - x) % ROW_LENGTH for x in row)


def motif():
    cell = (9, 10, 0, 1)
    return tuple((x + 2 * k) % ROW_LENGTH for k in range(SEQUENCE_LENGTH // len(cell)) for x in cell)


def interval_predictions(seq, a, beta=None):
    counts = [0] * ROW_LENGTH
    transitions = [[0] * ROW_LENGTH for _ in PITCHES]
    context_counts = [0] * ROW_LENGTH
    previous_interval = None
    yield [1 / ROW_LENGTH] * ROW_LENGTH
    for n, (previous_pitch, pitch) in enumerate(zip(seq, seq[1:])):
        base = [(count + a) / (n + ROW_LENGTH * a) for count in counts]
        if beta is not None and previous_interval is not None:
            base = [
                (count + beta * p) / (context_counts[previous_interval] + beta)
                for count, p in zip(transitions[previous_interval], base)
            ]
        yield [base[(x - previous_pitch) % ROW_LENGTH] for x in PITCHES]
        interval = (pitch - previous_pitch) % ROW_LENGTH
        counts[interval] += 1
        if beta is not None and previous_interval is not None:
            transitions[previous_interval][interval] += 1
            context_counts[previous_interval] += 1
        previous_interval = interval


def row_forms(row):
    forms = []
    for shift in PITCHES:
        prime = tuple((x + shift) % ROW_LENGTH for x in row)
        inversion = tuple((2 * row[0] - x + shift) % ROW_LENGTH for x in row)
        forms.extend((prime, prime[::-1], inversion, inversion[::-1]))
    return forms


def row_rule_predictions(seq, eps, prior_serial, fresh_w):
    uniform = 1 / ROW_LENGTH
    log_row, log_uniform = math.log(prior_serial), math.log1p(-prior_serial)
    first_row = seq[:ROW_LENGTH]
    forms = row_forms(first_row) if len(set(first_row)) == ROW_LENGTH else ()
    for k, pitch in enumerate(seq):
        pos = k % ROW_LENGTH
        segment = tuple(seq[k - pos:k])
        used = set(segment)
        if len(used) < pos or (k >= ROW_LENGTH and not forms):
            row_dist = [uniform] * ROW_LENGTH
        else:
            consistent = [form for form in forms if form[:pos] == segment] if k >= ROW_LENGTH else []
            fresh = fresh_w if consistent else 1
            row_dist = [fresh / (ROW_LENGTH - pos) if x not in used else 0 for x in PITCHES]
            for form in consistent:
                row_dist[form[pos]] += (1 - fresh_w) / len(consistent)
        row_dist = [(1 - eps) * p + eps * uniform for p in row_dist]
        weight = 1 / (1 + math.exp(log_uniform - log_row))
        yield [weight * p + (1 - weight) * uniform for p in row_dist]
        log_row += math.log(row_dist[pitch])
        log_uniform += math.log(uniform)


@cache
def tonal_data():
    from music21 import corpus, note

    def melody(work):
        part = corpus.parse(work).parts[0]
        return [n.pitch.pitchClass for n in part.stripTies().flatten().getElementsByClass(note.Note)]

    works = tuple(dict.fromkeys(corpus.chorales.Iterator(numberingSystem="riemenschneider", returnType="filename")))
    training = [melody(work) for work in works[:40]]
    check = melody(TONAL_CHECK)[:SEQUENCE_LENGTH]
    if len(check) != SEQUENCE_LENGTH:
        raise ValueError("The tonal check must have 36 notes.")
    return training, tuple(check)


TONAL_CHECK = "beethoven/opus18no1/movement1.krn"
IDYOM_COMMIT = "64e006c9b3d0d2d8cf4765fe65a051c80288ab8c"
IDYOM_ARCHIVE_HASH = "880c644a27935540777c9be27d9b999718401a99174fec2a3491a9410ff27482"


@cache
def idyom_source():
    # The upstream checkout has no Python packaging metadata.
    root = f"IDyOMpy-{IDYOM_COMMIT}"
    cache_dir = Path(__file__).resolve().parent / "__pycache__"
    cache_dir.mkdir(exist_ok=True)
    archive = cache_dir / f"{root}.zip"
    if archive.is_file():
        content = archive.read_bytes()
    else:
        url = f"https://codeload.github.com/GuiMarion/IDyOMpy/zip/{IDYOM_COMMIT}"
        with urlopen(url, timeout=30) as source:
            content = source.read()
    if hashlib.sha256(content).hexdigest() != IDYOM_ARCHIVE_HASH:
        raise ValueError(f"IDyOMpy source failed the SHA-256 check. Check {archive}.")
    if not archive.is_file():
        with NamedTemporaryFile(dir=cache_dir, delete_on_close=False) as download:
            download.write(content)
            download.close()
            Path(download.name).replace(archive)
    sys.path.insert(0, f"{archive}/{root}")

    from idyom.longTermModel import longTermModel

    original = longTermModel.mergeProbasPPM
    source = dedent(inspect.getsource(original))
    fixes = {
        "count_note = model.getCount(note)":
            "count_note = model.getCount(int(note))  # Upstream order-zero key bug.",
        "current_prob = count_note / count_total":
            "current_prob = count_note / denominator  # Upstream PPM-C blend bug.",
    }
    for old, new in fixes.items():
        if source.count(old) != 1:
            raise RuntimeError(f"Expected one IDyOMpy patch match for {old!r}")
        source = source.replace(old, new)
    patched = {}
    exec(compile(source, "<patched IDyOMpy mergeProbasPPM>", "exec"), original.__globals__, patched)
    longTermModel.mergeProbasPPM = patched["mergeProbasPPM"]


@cache
def pretrained_idyom(order):
    idyom_source()
    from idyom.longTermModel import longTermModel

    template = longTermModel("pitch", maxOrder=order, evolutive=True, use_original_PPM=True)
    training, _ = tonal_data()
    template.train(training)
    if set(template.getAlphabet()) != {str(x) for x in PITCHES}:
        raise ValueError("The IDyOMpy training alphabet must contain all twelve pitch classes.")
    return template


def idyom_predictions(seq, order):
    model = deepcopy(pretrained_idyom(order))
    prefix = []
    for pitch in seq:
        # Call IDyOMpy's PPM directly to skip the unused entropy calculations.
        scores = [model.mergeProbasPPM(prefix, x) for x in PITCHES]
        total = math.fsum(scores)
        assert math.isclose(total, 1, rel_tol=0, abs_tol=1e-9), (prefix, total)
        yield scores
        prefix.append(pitch)
        model.train([prefix], shortTerm=True)


def learners(settings):
    return (
        lambda seq: interval_predictions(seq, settings.a),
        lambda seq: interval_predictions(seq, settings.a, settings.beta),
        lambda seq: idyom_predictions(seq, settings.order),
        lambda seq: row_rule_predictions(seq, settings.eps, settings.prior_serial, settings.fresh_w),
    )


def measure(predict, seq):
    return math.fsum(
        -math.log2(distribution[pitch])
        for k, (pitch, distribution) in enumerate(zip(seq, predict(seq), strict=True))
        if k >= ROW_LENGTH
    ) / (len(seq) - ROW_LENGTH)


@cache
def sequences(n, seed):
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        row = list(PITCHES)
        rng.shuffle(row)
        rows.append(pri(row))
    notes = [tuple(rng.randrange(ROW_LENGTH) for _ in range(SEQUENCE_LENGTH)) for _ in range(n)]
    _, tonal_check = tonal_data()
    return ([motif()], [pri(P0)], rows, notes, [tonal_check])


@cache
def run_model(index, settings, n):
    predict = learners(settings)[index]
    scores = [[measure(predict, seq) for seq in group] for group in sequences(n, settings.seed)]
    op36 = scores[1][0]
    random_rows = scores[2]
    mid_rank = sum((x < op36) + 0.5 * (x == op36) for x in random_rows)
    rows = []
    for stimulus, values in zip(STIMULI, scores, strict=True):
        # Linear interpolation between sorted observations (NumPy's linear method).
        low, high = np.percentile(values, [5, 95], method="linear") if len(values) > 1 else (None, None)
        rows.append({
            "model_number": index + 1,
            "model": MODELS[index],
            "stimulus": stimulus,
            "n_sequences": len(values),
            "mean_bits": math.fsum(values) / len(values),
            "p5_bits": low,
            "p95_bits": high,
            "op36_percentile_among_random_rows": 100 * mid_rank / len(random_rows) if stimulus == "Op. 36 row" else None,
        })
    return rows


def run(settings=Settings(), n=1000):
    model_parameters = (("a",), ("a", "beta"), ("order",), ("eps", "prior_serial", "fresh_w"))
    return [
        run_model(i, Settings(seed=settings.seed, **{key: getattr(settings, key) for key in keys}), n)
        for i, keys in enumerate(model_parameters)
    ]


def meets_prediction_one(score, random_rows):
    return CHANCE <= score and random_rows["p5_bits"] <= score <= random_rows["p95_bits"]


def transposition_counts(results, settings):
    transposed = [pri(tuple((pitch + shift) % ROW_LENGTH for pitch in P0)) for shift in PITCHES]
    return [
        sum(meets_prediction_one(measure(predict, seq), model[2]) for seq in transposed)
        for predict, model in zip(learners(settings), results, strict=True)
    ]


def predictions(results):
    motif_score, row, random_rows, notes, _ = zip(*results, strict=True)
    score = [entry["mean_bits"] for entry in row]
    motif_bits = [entry["mean_bits"] for entry in motif_score]
    return (
        all(meets_prediction_one(s, r) for s, r in zip(score[:3], random_rows[:3])),
        CHANCE - score[3] >= 2 and abs(notes[3]["mean_bits"] - CHANCE) <= 0.1,
        all(m < s for m, s in zip(motif_bits[:3], score[:3])) and score[3] < motif_bits[3],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--robust", action="store_true", help="check prediction changes across settings and row transpositions")
    args = parser.parse_args()
    defaults = Settings()
    results = run(defaults)
    with open("results.csv", "w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, FIELDS, lineterminator="\n")
        writer.writeheader()
        for model in results:
            for row in model:
                writer.writerow({key: f"{value:.3f}" if isinstance(value, float) else value for key, value in row.items()})
    baseline = predictions(results)
    print("Predictions:", *("held" if status else "failed" for status in baseline))
    if args.robust:
        for name, values in ALTERNATIVES.items():
            for value in values:
                trials = predictions(run(replace(defaults, **{name: value})))
                flips = [str(i) for i, (before, after) in enumerate(zip(baseline, trials), 1) if before != after]
                print(f"{name}={value}: {', '.join(flips) if flips else 'no flips'}", flush=True)
        for name, count in zip(MODELS, transposition_counts(results, defaults), strict=True):
            print(f"{name}: {count}/{ROW_LENGTH} transpositions meet Prediction 1's conditions", flush=True)


if __name__ == "__main__":
    main()
