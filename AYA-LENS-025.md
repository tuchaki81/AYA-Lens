# AYA Lens 025 · Bidirectional regeneration and recursive self-inquiry

[Visit](PARTICIPATE-025.md) · [Source](lens025.py) · [Tests](test025.py) · [Example](visit025.json) · [Controls](results025.json)

A remembered question can guide the search for an origin. Finding a recipe that regenerates it does not establish which recipe was used historically. This study measures the difference and tests how a recommendation changes when the objective changes.

## Reproduce offline

Use Python 3.11+ and the standard library from the repository root.

```sh
python lens025.py > trace.json
python lens025.py --verify trace.json
python lens025.py --screen
python lens025.py --input visit025.json
python lens025.py --benchmark > local-results.json
python -m unittest
```

The input contains two independent exercises. Use ascending pairs with distinct digits from 1 to 8. Observed and absent lists constrain the 120 labeled cubes with opposite poles 3 and 6. The target must be withheld. A contradiction suspends the corresponding exercise. No votes, generated pairs or affinities filter the compatible worlds.

## Search in both directions

1. Compute the ordinary origins of the target from observations alone, using the Lens 024 channels. Record the first-discovery dream tree, paths of three observed edges and sum-nine flips.
2. Independently build a tree that excludes the target throughout. Start a second tree with the target as a goal. In each synchronous round combine one goal with a target-free sibling from an earlier round. Keep the other endpoints when the pairs share one vertex. Record all first-discovery parent pairs in goal-first order. Add the inverse flip as another candidate. Depth is bounded from one to five.
3. Exclude the target and explicitly present or absent pairs. Replay each proposed idea alongside observed edges, with the goal removed from the starting inputs. Require a new direct route relative to the initial record. This tests generative sufficiency. The history records earliest routes, so novelty is relative to that convention.
4. In full mode replay all eligible ideas and compare the successful set with the backward set. In screened mode replay only backward candidates. The intersection is audited in both modes.

The example starts with 13, 26 and 67. Goal 47 and sibling 67 suggest 46. Combining 46 with 26 suggests 24. In forward replay, idea 24 with 26 generates 46, while 26 and 67 generate 27. The second round produces 47 from either 46 + 67 or 24 + 27. The inverse flip also supplies 25. All three hints (24, 25, 46) work.

### Circularity and independent support

Each returned hint has a known target-dependent origin. Using that origin as proof of the target would be circular. A separate field checks for a target-free association. Neither association is evidence. The independent solver classifies each hint from verified facts alone. For a forced verdict the audit greedily removes redundant facts to produce an inclusion-minimal signed certificate. It need not be the shortest certificate. Counterfactual fields give the remaining world count and target verdict if the hint were independently verified present or absent. Impossible branches are labeled conflict.

In the example the initial 18 worlds leave 47 open. Confirming 24 would leave eight worlds, denying it ten. Both branches still leave 47 open. The association 27 is impossible as an edge because 26 and 67 are observed. It can still participate in a dream.

ICOER compares the two candidate sets as 28-dimensional binary vectors using ((1 + cosine)/2)^12. It is undefined for an empty vector and omitted as a score in screened mode (null). Perfect agreement in the example coexists with an unknown answer. The Narraton chain links the input and digests of the two directions, meeting audit and risk evaluation. Replay checks reproducibility, not who produced the file.

## Search benchmark

Select one distinct five-edge base per labeled cube in sorted order by a fixed digest independent of scores. Exclude the evaluation bases used in 023 and 024 and any containing a four-edge Lens 022 training base or the workshop base. Require multiple compatible worlds. For each originally generated open target, remove one observed edge at a time. Retain cases in which all recorded routes disappear. Search receives only the four remaining observations, target and depth two. The removed edge is available for scoring afterward.

| Measurement | Result |
|---|---:|
| Orphan cases | 475 |
| Exhaustive candidate replays | 10,925 |
| Screened candidate replays | 2,572 |
| Successful replays in either method | 2,572 |
| Successful ideas missed by screening | 0 |
| Expected successes from equally many uniform random candidates | 674.70 |
| Cases containing the removed edge among matches | 475 |
| Cases with only the removed edge as a match | 3 |
| Cases with an alternative match | 472 |

The screen saved 76.46% of forward candidate replays. This excludes reverse search, certificate generation and setup. It does not measure wall-clock speed. The control computes expected successful candidates as pool size times the exhaustive success fraction for each case. It measures matches, not questions answered.

Of the 2,572 matches, 110 hints were forced present, 626 forced absent and 1,836 open under the remaining facts. The operator can recover a recipe even when that recipe includes an impossible edge. The protocol deliberately includes the removed edge in both candidate pools. Recovering its identity uniquely is a much harder test. The count of dream-only recoveries removes the inverse flip from the backward candidate generator, while retaining standard forward replay.

## Branch imbalance and false consensus

The second exercise uses 13, 15, 24 and 37 with target 57. It considers both possible outcomes of each query under a uniform prior. For n worlds, let a and b be branch sizes, W the largest unresolved branch and G the expected information gain in bits. The experimental score is G − λ W |a − b| / n². Use positive-gain queries only. Break score ties by fewer unresolved worlds, smaller W and lexical order. The default λ is 1. This is one proposed rule, with weights 0.5 and 2 included for sensitivity.

| Query | Chance of immediate resolution | Expected gain (bits) | Largest ambiguous branch |
|---|---:|---:|---:|
| 25 | 1/6 | 0.316689 | 5 |
| 23 | 0/6 | 0 | 3 |
| 18 | 2/6 | 0.251629 | 4 |

The default score chooses 18. A strict majority for 25 is optimal for gain and suboptimal for coverage. The ballot audit compares only the supplied options, accepts every tied optimum and returns null when there is no strict majority. The ballots are synthetic. A flag concerns the stated objective and does not characterize the voters.

### Unrestricted one-query controls

On the same 120 fresh bases, consider every other open pair. There are 988 tasks and 3,803 compatible world-target instances. Each rule asks once per task. Resolution is summed over worlds, while W and gain are averaged over tasks.

| Rule | Resolved | Mean W | Mean gain (bits) |
|---|---:|---:|---:|
| Curiosity | 3,007 | 0.8057 | 0.7990 |
| Minimax | 2,933 | 0.7287 | 0.7850 |
| Hybrid | 3,017 | 0.7773 | 0.7960 |
| Coverage | 3,029 | 0.7834 | 0.7976 |
| Balanced, λ = 0.5 or 1 | 3,029 | 0.7834 | 0.7976 |
| Balanced, λ = 2 | 2,961 | 0.8340 | 0.7885 |

The default ties the coverage control on these aggregates. A stronger penalty performs worse. The cases overlap within one finite family. These are scripted controls and cannot establish performance by human or AI participants.

## Across scales

Send goal 47 from layer 1 to each depth 2–18 by reversing the adjacent Lens 021 routes. At the remote layer combine it with the same assumed local observations 13, 26 and 67. Return the dream candidates along inward routes, then replay locally. All 17 round trips reproduce 24 and 46. Cutting the last outbound boundary prevents delivery. This simulation assumes known addressing, lossless transmission and complementary copies. It does not infer missing observations from other scales.
