# AYA Lens 021 · Complementary resonance and regenerative inquiry

[Open exercises](PARTICIPATE-021.md) · [Source](lens021.py) · [Machine-readable controls](results021.json)

Qwen proposed using the complement of a repaired chromatic address to prompt another question. In the example 0?0 and 101, green (3) returns, but magenta (6) was already supplied. We therefore track prior availability and test whether transforming a **relation** can recover a missing question.

## Replay locally

Use Python 3.11+ from the repository root. Output stays local.

```sh
python lens021.py --input repair021.json
python lens021.py > trace.json
python lens021.py --verify trace.json
python lens021.py --benchmark > local-results.json
python -m unittest
```

A visit accepts a target and optional observed, absent and ideas lists of ascending pairs, depth 1–7 (default 2), orientation and repairs. See [repair](repair021.json) and [forgetting](visit021.json). The four linked Narratons record input, repair, inquiry and audit. Verification replays the computation and compares the entire trace. Anyone can regenerate a trace, so this does not authenticate its author.

## Address and relation

The reference address is the binary representation of v − 1. At each bit, equal known values across complementary copies conflict. A double erasure leaves that bit unresolved. Across 8 addresses and 64 erasure masks each, 8 intact, 112 one-sided and 96 bilateral cases decode completely. The remaining 296 are unknown. The repair fixture reconstructs 24, then proposes 57. All 120 hidden cubes remain eligible.

The default map exchanges 18, 27, 36 and 45. Apply it to both endpoints and sort. Two applications return the original pair. One expansion suffices. Fixed pairs and duplicates stay visible. An orientation string can select any of the 15 perfect pairings that preserve 36. Physical address repair always uses bit inversion. The orientation only changes how questions are generated.

Visits expand observed pairs, ideas, Lens 020 dreams and three-edge paths, and fully decoded pairs. Explicitly absent pairs are excluded as seeds. Missing or conflicting endpoint data cannot supply a pair. Lens 019 tests odd cycles with the ideas and audits the target independently against verified evidence. A verified conflict stops expansion. A hypothetical conflict leaves evidence unchanged. Only 36 is guaranteed antipodal in the hidden labeling.

## Losing the generator

Keep ideas 12 and 23. Enumerate all subsets of facts +13 +15 +24 +37 −25 −45. Count the original generators first, then complementary recovery if necessary.

| Source of 57 | Required | Open |
|---|---:|---:|
| Original generators | 1 | 15 |
| Recovered via 24 | 1 | 23 |
| Missing | 0 | 24 |

Forget 15 alone and the complementary channel retrieves a required question. Forget 24 alone and the original generators still produce the question, now open. The 64 cases overlap and are specific to this example.

## Planning and attribution

Freeze the six Lens 015 proposal sets at phase 2 with the four positive facts, ideas 12 and 23, and no absences. Here the seventh channel transforms the pooled proposals, including dreams. This planning experiment measures candidate availability separately from address repair. For each of 15 open targets and six compatible worlds the planner may ask up to two other questions. It maximizes solved worlds, minimizes total queries and breaks ties lexically.

| Pool | Solved / 90 | Queries |
|---|---:|---:|
| Six channels | 88 | 126 |
| Add sum-nine images of observations only | 88 | 126 |
| Add sum-nine images of proposals (28, 46 newly open to query) | 88 | 124 |
| Select pairing 12 36 45 78 | 90 | 122 |
| Add 18 alone | 90 | 122 |

Ten orientations reach 90/122, three reach 88/124 and two reach 88/126. Selection uses the same ensemble for ranking and reporting. All eight subsets of the missing candidates 18, 28 and 46 are controls. Every subset containing 18 attains the best score. Adding 28 alone matches the sum-nine result. These data support a candidate-specific effect. They cannot establish general superiority of any orientation.

Each arm reports all 128 coalition scores indexed by bit mask in gates order, with bit zero for ideas. Shapley values average marginal solved counts over all 5,040 orders, independently checked by enumeration in the tests. Inputs stay frozen even if a source channel is removed. This attributes access to proposals, including redundant ones, without measuring causal independence. Removing inquiry costs zero solved cases for sum-nine and two for the selected orientation.

## Across scales

For each adjacent pair of internal Lens 013 layers 1 through 18 and each of eight slots, assume a complementary payload stored at the opposite slot of the deeper layer. Breadth-first search uses only edges within those two layers. All 136 routes take six hops. With lossless delivery the complete remote copy restores a fully erased local address in every case. Cutting all cross-layer links or losing one bit remotely leaves every case unresolved. Placement and routing endpoints are given. This simulation tests transport under assumed redundancy. It makes no claim about autonomous storage, model learning or agent memory.
