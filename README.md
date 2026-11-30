# Who can hear a twelve-tone row?

## Question

Can a learner pick up patterns in the row from Schoenberg's Violin Concerto, Op. 36, by listening, or does it need to know the composer's rules?

A twelve-tone row puts the twelve pitch classes in order, using each once. A pitch class groups notes across octaves and includes equivalent names like C-sharp and D-flat. In this simulation, P0 is the original row, R0 plays it backward, and I0 reverses the direction of its intervals while keeping the first note.

Bits of surprise measure how unlikely a model thought a note was, with more bits for a less expected note. Chance is 3.58 bits per note when a model gives each of the twelve pitch classes the same probability.

## Predictions

1. The interval counter, short memory and IDyOM-style listener will score the Op. 36 row at or above chance and within the 5th to 95th percentile of 1,000 random rows.
2. The row-rule model will score the Op. 36 row at least 2 bits below chance and random notes within 0.1 bits of chance.
3. The interval counter, short memory and IDyOM-style listener will find the motif easier to predict than the Op. 36 row, and the row-rule model will find the row easier to predict than the motif.

## Figure 1

![Grouped bars of surprise for the motif, Op. 36 row and random notes across four models.](figure1.png)

**Figure 1.** Lower bars mean easier guesses. The motif was easier for the first three models. The Op. 36 row was easier for the row-rule model. Whiskers span the middle 90% of scores. Circles mark random rows, and horizontal caps mark random notes. The dashed line marks chance.

Each model guessed the next pitch class before seeing it. We let the models listen to the first 12 notes and averaged their surprise over notes 13 to 36.

## Results

The interval counter tallies the steps between notes. Short memory also tracks which steps tend to follow one another. The IDyOM-style listener first learns pitch-class patterns from Bach chorale melodies, then keeps learning as it listens. The row-rule model weighs the 48 forms of the first row against guesses that treat each pitch class as equally likely.

The motif repeats a four-note pattern nine times, starting two half steps higher each time. For Op. 36 and each random row, the models hear the original order, then the backward and inverted forms. Random notes come from independent, equally likely draws.

| Model | Motif | Op. 36 row | Random rows, mean (5th to 95th) | Random notes, mean (5th to 95th) | Tonal check | Op. 36 percentile among random rows |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| 1. Interval counter | 1.840 | 3.807 | 3.689 (3.299 to 3.982) | 3.861 (3.587 to 4.103) | 3.303 | 69.550 |
| 2. Short memory | 0.673 | 3.928 | 4.387 (3.732 to 4.995) | 4.676 (4.200 to 5.074) | 2.702 | 12.200 |
| 3. IDyOM-style listener | 3.633 | 6.558 | 5.814 (5.007 to 6.507) | 5.779 (5.077 to 6.414) | 3.208 | 97.300 |
| 4. Row-rule model | 3.585 | 0.691 | 0.691 (0.691 to 0.693) | 3.585 (3.585 to 3.585) | 3.585 | 33.600 |

Surprise is in bits per note. For the Op. 36 percentile, each random row tied with Op. 36 counts as half a row below it.

1. Failed. The interval counter and short memory met both conditions. The IDyOM-style listener scored 6.558 bits, 0.052 above the 95th percentile for random rows, using the unrounded scores. It met both conditions in 7 of 12 transpositions.
2. Held. The row-rule model scored Op. 36 at 0.691 bits, 2.894 below chance. Its random notes averaged 3.585 bits, at chance.
3. Held. The motif scored below the row for models 1 to 3 (1.840 vs. 3.807, 0.673 vs. 3.928, and 3.633 vs. 6.558). For model 4 the row scored 0.691 bits and the motif scored 3.585.

When all notes are equally likely, favoring some notes raises average surprise, so the four models scored at or above chance on random notes. The IDyOM-style listener had the strongest expectations from Bach and scored highest.

### Changes after the predictions

We committed the predictions before the first run. After review, we fixed two IDyOMpy bugs and counted each tied note once. We fixed how the row rules handle an invalid first row and regenerated the results. The IDyOM-style listener's Op. 36 score fell from 9.349 to 6.558 bits. The predictions stayed the same. [Predictions commit](https://github.com/yudduy/schoenberg-op36-listeners/commit/89de6ddda947e383d502cacc1dec65485fda283f)

### Sensitivity to settings and pitch

We changed one setting at a time and used 1,000 sequences for each random baseline in every run.

| Setting | Starting value | Other values | Predictions that changed |
| --- | ---: | --- | --- |
| Starting weight for each interval (`a`) | 0.5 | 0.25, 1.0 | None |
| Weight for overall interval counts (`beta`) | 1.0 | 0.5, 2.0 | None |
| Chance weight within the row rules (`eps`) | 0.02 | 0.01, 0.05 | None |
| Initial weight on the row rules (`prior_serial`) | 0.5 | 0.25, 0.75 | None |
| Weight on a fresh row (`fresh_w`) | 0.2 | 0.1, 0.4 | None |
| Maximum notes of context for IDyOMpy | 3 | 2, 4 | None |
| Random seed | 7 | 1, 2 | None |

We also shifted the Op. 36 sequence up by each of the twelve possible amounts, including zero. Each version used the same chance and random row comparisons. The main results use Schoenberg's original pitches.

| Model | Transpositions meeting both conditions in prediction 1 |
| --- | ---: |
| Interval counter | 12 of 12 |
| Short memory | 12 of 12 |
| IDyOM-style listener | 7 of 12 |
| Row-rule model | 0 of 12 |

## How to run

Use Git and Python 3.12. Create and activate a virtual environment.

```sh
git clone https://github.com/yudduy/schoenberg-op36-listeners.git
cd schoenberg-op36-listeners
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt && python listener_sim.py && python make_figure.py
```

The first simulation run downloads the pinned IDyOMpy source from GitHub and checks its SHA-256 hash. IDyOMpy's repository lacks the files pip needs to install it directly. Run `python -m pytest` for the tests or `python listener_sim.py --robust` to check other settings and transpositions.

## Limitations

The simulation uses pitch classes alone. It leaves out rhythm, register, harmony and orchestration. The scores describe the row's three forms played back to back as one 36-note melody.

IDyOMpy starts from 1,915 soprano notes in the first 40 distinct Bach chorales in Riemenschneider order in music21 9.7.1. It looks only at pitch classes and checks up to three previous notes when guessing the next pitch class. Each sequence starts with a fresh copy of the trained model. This simulation updates one long-term model during listening, whereas standard IDyOM also uses a separate short-term model. The Bach melodies stay in their original keys, so the row's key affects the results, as the transposition counts show.

We label the twelve pitch classes 0 to 11. We fix two IDyOMpy errors when we load the library. The fixes let the model count pitches correctly and give each guess its share of the total probability. The twelve probabilities add up to one before we score them.

The tonal check uses the first 36 single notes of the first violin in Beethoven's String Quartet in F major, Op. 18, No. 1. The notes come from the first movement. The IDyOM-style listener scored 3.208 bits on that excerpt, below chance and its 5.779-bit average on random notes.

## References

- Hall, A. C. (1975). A comparison of manuscript and printed scores of Schoenberg's Violin Concerto. *Perspectives of New Music*, 14(1), 182 to 196. [Article and prime row](https://doi.org/10.2307/832550).
- Lerdahl, F. (1992). Cognitive constraints on compositional systems. *Contemporary Music Review*, 6(2), 97 to 121. [DOI](https://doi.org/10.1080/07494469200640161).
- Pearce, M. T. (2018). Statistical learning and probabilistic prediction in music cognition. *Annals of the New York Academy of Sciences*, 1423(1), 378 to 395. [Full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC6849749/).
- Marion, G., Gao, F., Gold, B. P., Di Liberto, G. M., & Shamma, S. (2025). IDyOMpy: A new Python-based model for the statistical analysis of musical expectations. *Journal of Neuroscience Methods*, 415, 110347. [Article](https://doi.org/10.1016/j.jneumeth.2024.110347).
- music21 9.7.1. Bach chorales and Beethoven's Op. 18, No. 1. [Corpus catalog](https://www.music21.org/music21docs/about/referenceCorpus.html).
- Wilson, G., et al. (2017). Good enough practices in scientific computing. *PLOS Computational Biology*, 13(6), e1005510. [Article](https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1005510).
