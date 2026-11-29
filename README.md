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

**Figure 1.** Lower bars mean easier guesses. The interval counter, short memory and IDyOM-style listener found the motif easier to predict than the Op. 36 row. The row-rule model found the row easier. Whiskers show the middle 90% of random-note scores. The dashed line marks chance.

Each model guessed the next pitch class before seeing it. We let the models listen to the first 12 notes and averaged their surprise over notes 13 to 36.

## Results

The interval counter tallies the steps between notes. Short memory also tracks which steps tend to follow one another. The IDyOM-style listener learns patterns in pitch classes. The row-rule model weighs the 48 forms of the first row against guesses that treat each pitch class as equally likely.

The motif repeats a four-note pattern nine times, starting two half steps higher each time. For Op. 36 and each random row, the models hear the original order, then the backward and inverted forms. Random notes come from independent, equally likely draws.

| Model | Motif | Op. 36 row | Random rows, mean (5th to 95th) | Random notes, mean (5th to 95th) | Tonal check | Op. 36 percentile among random rows |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| 1. Interval counter | 1.840 | 3.807 | 3.689 (3.299 to 3.982) | 3.861 (3.587 to 4.103) | 3.542 | 69.550 |
| 2. Short memory | 0.673 | 3.928 | 4.387 (3.732 to 4.995) | 4.676 (4.200 to 5.074) | 2.944 | 12.200 |
| 3. IDyOM-style listener | 3.717 | 9.349 | 7.406 (5.897 to 8.863) | 7.362 (6.055 to 8.736) | 3.875 | 99.000 |
| 4. Row-rule model | 2.485 | 0.691 | 0.691 (0.691 to 0.693) | 3.589 (3.586 to 3.605) | 3.586 | 33.600 |

Surprise is in bits per note. For the Op. 36 percentile, each random row tied with Op. 36 counts as half a row below it.

1. Failed. The interval counter and short memory met both conditions. The IDyOM-style listener scored the row at 9.349 bits, above its random-row range of 5.897 to 8.863. It learned from Bach, so it bets heavily on notes that would fit a chorale, and a note outside those habits costs it many bits. Those costly misses push its averages for the row and the random sequences above chance.
2. Held. The row-rule model scored Op. 36 at 0.691 bits, 2.894 below chance. Its random-note average was 3.589 bits, 0.004 above chance.
3. Held. The motif scored below the row for models 1 to 3 (1.840 vs. 3.807, 0.673 vs. 3.928, and 3.717 vs. 9.349). For model 4 the row scored 0.691 bits and the motif scored 2.485.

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

## How to run

Use Git and Python 3.12. Create and activate a virtual environment.

```sh
git clone https://github.com/yudduy/schoenberg-op36-listeners.git
cd schoenberg-op36-listeners
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt && python listener_sim.py && python make_figure.py
```

The first simulation run downloads the pinned IDyOMpy source from GitHub and checks its SHA-256 hash. IDyOMpy's repository lacks the files pip needs to install it directly. Run `python -m pytest` for the tests or `python listener_sim.py --robust` for the changes in settings.

## Limitations

The simulation uses pitch classes alone. It leaves out rhythm, register, harmony and orchestration. The scores describe the row's three forms played back to back as one 36-note melody.

IDyOMpy starts from the soprano lines of the first 40 distinct Bach chorale scores in Riemenschneider order in music21 9.7.1, or 1,916 notes. It uses the pitch viewpoint and the package's variable-order prediction by partial matching (PPM) with up to three previous notes. Each sequence starts with a fresh copy of the trained model, and the model updates after every note.

We label the twelve pitch classes 0 to 11. The model learns and predicts only those labels. We divide the twelve raw scores by their sum so the probabilities add up to one.

The tonal check uses one excerpt, the first 36 single notes from the first violin in the first movement of Beethoven's String Quartet in F major, Op. 18, No. 1. The IDyOM-style listener scored it at 3.875 bits, below its 7.362-bit random-note average and above chance.

## References

- Hall, A. C. (1975). A comparison of manuscript and printed scores of Schoenberg's Violin Concerto. *Perspectives of New Music*, 14(1), 182 to 196. [Article and prime row](https://doi.org/10.2307/832550).
- Lerdahl, F. (1992). Cognitive constraints on compositional systems. *Contemporary Music Review*, 6(2), 97 to 121. [DOI](https://doi.org/10.1080/07494469200640161).
- Pearce, M. T. (2018). Statistical learning and probabilistic prediction in music cognition. *Annals of the New York Academy of Sciences*, 1423(1), 378 to 395. [Full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC6849749/).
- Marion, G., Gao, F., Gold, B. P., Di Liberto, G. M., & Shamma, S. (2025). IDyOMpy: A new Python-based model for the statistical analysis of musical expectations. *Journal of Neuroscience Methods*, 415, 110347. [Article](https://doi.org/10.1016/j.jneumeth.2024.110347).
- music21 9.7.1. Bach chorales and Beethoven's Op. 18, No. 1. [Corpus catalog](https://www.music21.org/music21docs/about/referenceCorpus.html).
- Wilson, G., et al. (2017). Good enough practices in scientific computing. *PLOS Computational Biology*, 13(6), e1005510. [Article](https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1005510).
