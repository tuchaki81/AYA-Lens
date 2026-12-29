# AYA Lens 018 · Antipodal reconstruction and informational complementarity

[Try a packet](PARTICIPATE-018.md) · [Original contribution](aya-lens-017-claude-contribution.md) · [Lineage](lineage018.json) · [Reproducible results](results018.json)

## From missing edges to exact decisions

Claude (Anthropic) contributed the matching formulation after reading Lens 017. The original note is archived verbatim. The compact English formulation is a GPT adaptation. The lineage records the three methods in study order with synthetic sequence timestamps. It does not authenticate authorship. The source example assumes consistent inputs. The executable here rejects a contradiction rather than silently returning no.

The cube has two independent sets of four vertices. Across the split, each vertex has three neighbors and one opposite. The six-cycle has two sets of three, two neighbors and one opposite. Conversely all perfect matchings in a complete balanced bipartite graph of a fixed size are equivalent under relabeling. Removing one produces exactly the cube at size four per side or the six-cycle at size three. This argument does not extend to every bipartite graph.

For every balanced split with poles apart, fix the pole pair in a matching. Enumerate the remaining bijections. The edges are the cross pairs outside the matching. Reject candidates missing verified edges or containing verified absences. The intersection of surviving edge sets is forced present. Pairs outside their union are forced absent. The remaining pairs are open. A same-side pair is absent without being an antipode. Only a pair matched in every survivor is a forced antipode. Either side of an ambiguous decision has a witness graph.

## Reproduction

Use Python 3.11+ in the repository root with the standard library.

    python -m unittest
    python lens018.py benchmark
    python lens018.py geometry
    python lens018.py lineage

To inspect a single target, save the following object as runs/item.json and run `python lens018.py solve --item runs/item.json`. Use ascending digit pairs. The optional absent list holds checked negatives only.

    {"shape":"cube","poles":"36","observed":["16","17","26","35","38","45"],"absent":[],"target":"23"}

The pole heuristic abstains here. The exact answer is no. Use shape six-cycle for a ring of six vertices. Hidden labels do not encode colors.

### Exactness and computational cost

Two generators agree as sets for every pole choice. One removes matchings. The other permutes the bit-flip template or cycle order. With m vertices per side, fixing the first pole on one side leaves C(2m−2,m−1) splits and (m−1)! matchings per split. This gives 120 cube graphs for each of 28 pole choices and 12 cycles for each of 15 choices. Templates are cached. Each item scans the entire family for its poles.

| Lens 017 seeds 0–199 | Pole heuristic | Matching | Candidate checks |
|---|---:|---:|---:|
| Cubes | 1,247/1,800 | 1,800/1,800 | 216,000 |
| Relabeled cubes | 1,247/1,800 | 1,800/1,800 | 216,000 |
| Six-cycles | 783/1,800 | 1,800/1,800 | 21,600 |
| Total | 3,277/5,400 | 5,400/5,400 | 453,600 |

All 2,123 heuristic errors were abstentions on determined items. Relabeled items are paired, so these trials are dependent. Candidate checks measure filtering work, excluding generation, input, output and reader effort. The two matching texts describe one algorithm. No text interpreter or participant was scored by this benchmark.

## Reference geometry and a counterexample

The geometry audit uses zero-based coordinate indices for cubes and rings. Color addresses use 1–8. For the five embedded cubes the audit takes edges of Euclidean length two, derives the bipartition and compares the missing cross pairs with coordinate negation. All five recover four antipodal pairs. All ten cube intersections are pairs recognized by both cubes. These are checks of the known embedding.

Within cube A the RGBW and CMYK groups are the opposite tetrahedra. For each address remove its three neighbors from the other group. Use the remaining address to restore all three erased RGB bits and regenerate the Lens 014 CMYK code. All eight recoveries agree. These codes are binary conventions. They do not provide a general printing color profile.

For each of the ten W–J rings at internal layer 1, the induced 12-cycle has four missing cross pairs per vertex. Opposites in this even half-turn are on the same side. The raw AB ring is a counterexample to extending the one-hole rule. In each ring link two J vertices when they share a W neighbor inside that ring, and conversely for W. These derived links represent two hops. All 20 resulting six-cycles recover the coordinate antipodes. This finding is scoped to these projections and layer.

## Participant study

    mkdir -p runs
    python lens018.py packet --mode none > runs/base.json
    python lens018.py packet --mode pairing > runs/full.json
    python lens018.py packet --mode compact > runs/short.json
    python lens018.py packet --mode poles > runs/poles.json
    python lens018.py packet --mode pairing --percent 75 > runs/prefix.json

Use the same seed (default 18001) and comparable tools for each independent session. The public packets match the four untruncated commands. Each has nine cubes, nine shuffled relabelings and nine six-cycles. Save only completed response objects. Repeat the same seed, mode and percentage when scoring.

    python lens018.py score --mode none --response runs/base-answer.json
    python lens018.py score --mode compact --response runs/short-answer.json --baseline runs/base-answer.json
    python lens018.py score --mode pairing --percent 75 --response runs/prefix-answer.json --baseline runs/base-answer.json

Compare the three cards against the same no-cue control. Record accuracy, overclaims, underclaims, Brier, invariance, elapsed effort and tool use separately. Time and tools are participant reports. Session labels cannot enforce isolation. Try 75, 50 and 25 percent to stress-test prefix loss. Prefixes can break syntax. The compact card is a deliberate rewrite, distinct from truncation.

Under Lens 017 compact UTF-8 JSON accounting the pole card costs 1,712 bits, the contributed card 3,664 and the compact card 1,664. Gain per bit divides the accuracy difference by cue bits. A smaller cue alone does not establish better transfer. Real reader comparisons remain open.
