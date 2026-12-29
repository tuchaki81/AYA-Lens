# AYA Lens 024 · Orphan inquiry, minimax and regenerative cognition

[Open exercises](PARTICIPATE-024.md) · [Code](lens024.py) · [Tests](test024.py) · [Results](results024.json)

A stored question can lose its generators. Can a different hypothesis regenerate it? When selecting a query, does reducing the largest ambiguous branch also help answer the target? These are separate experiments. All results below come from finite scripted controls.

## Reproduce locally

Use Python 3.11+ and the standard library from the repository root.

```sh
python lens024.py > trace.json
python lens024.py --verify trace.json
python lens024.py --orphan 25 27
python lens024.py --input regenerate024.json --try-idea 24
python lens024.py --export > inherited.json
python lens024.py --inherit inherited.json
python lens024.py --benchmark > local-results.json
python -m unittest
```

## What counts as a route?

Visits track the target separately from its origins. A dream round combines pairs sharing a vertex. Only first-discovery parents are recorded, including ties. The full association tree is rebuilt synchronously to depth 1–7, so removing an internal node can also remove descendants. The other two channels use observed three-edge paths and the sum-nine image of an observation or idea. The image is a reference transformation. Hidden labels need not respect it.

The [visit](visit024.json) starts with present edges 13, 15, 24, 37 and ideas 12, 23. The immediate routes to 57 are 15+17, 25+27, 35+37, path 5137 and flip of 24. Blocking 25 and 27 removes just one route. The highest-gain dream query changes from 25 to 45, each worth 0.316689 bits. All six compatible cubes remain, with target entropy 0.918296 bits. Unrestricted curiosity can still ask about 25.

The initial stage uses all inputs. The pruned stage blocks the listed pairs everywhere in the dream tree, including regeneration. The CLI orphan list replaces the fixture's prune list. Verified facts, paths and flip inputs are unchanged by pruning. The forgotten stage also removes the forget list from the local observations, absences and ideas. In the example removing 15 and 24 leaves 24 compatible cubes and no recorded route. A trial can then insert one offered idea. This does not change the evidence.

- Anchored means a live route exists with no previously recorded route missing.
- Partial means routes remain while some previously seen routes are missing.
- Association orphan means all previously present dream routes disappeared but a different channel survives.
- Orphan means a remembered or inherited question has no current route. Unanchored denotes no known prior origin.
- Regenerated marks a transition from no current route to a live route.
- The separate verdict can be yes, no, unknown or conflict. Refutation concerns the target edge. It does not erase its genealogy.

The target is withheld from inputs. Known absences can still arise as associations. A verified conflict suspends planning and search. ICOER reports affinity of the two endpoint indicator vectors with exponent 12. This is a coarse overlap diagnostic with no evidential weight.

## Alternative origins

In [a second example](regenerate024.json), 47 originally comes from flipping 25. Forgetting 25 leaves 18 worlds instead of eight. Inserting idea 24 makes 24+27 and 46+67 available in round two. Both routes are new to this recorded history. All 18 worlds remain and 47 stays open.

The loss audit starts with every initially generated open target on the fresh bases, depth two, no ideas and no pruning. It removes each of five observations separately. Of 1,270 trials, 843 retained a route and 427 lost every recorded route. Reintroducing the removed pair as an idea worked in all 427. Excluding that pair, search found a previously unseen direct route in 414 cases, including 362 with a new dream route. The latter count helps isolate the shortcut of flipping an inverse hint.

Each orphan has 22 eligible alternative ideas. Across 9,394 trials of one alternative, 1,320 worked (14.05%). Exhaustive availability (414/427) describes a search with access to the target and every candidate. It is not a one-shot success rate. Novelty is relative to recorded first-discovery routes, not every derivation in the graph. Deletion alone did not create the demonstrated routes.

## One-query risk controls

Use a uniform distribution over compatible labeled cubes. Consider only other queries splitting the worlds into two nonempty branches. In the trace, presence comes first. Count each branch's worlds as unresolved only if its target is still ambiguous. Three risk measures are the largest unresolved branch, the total number of unresolved worlds and the expected residual binary entropy of the target in bits. This is our experimental interpretation of a minimax suggestion. It does not purport to reproduce an unpublished risk specification.

- Curiosity maximizes expected information gain and abstains at zero.
- Minimax minimizes the three risk measures in order. It can ask an uninformative question.
- Hybrid first requires positive gain, then applies minimax. It abstains if none qualify.
- Coverage uses the unrestricted Lens 022 objective of minimizing total unresolved worlds. It abstains if immediate coverage cannot improve.
- Random averages exactly over eligible choices with uniform weights, reported to six decimals.

Lexical order breaks remaining ties. Gains are rounded to 12 decimals. The full policy comparison is independent of the dream filter. In the initial 57 example curiosity chooses 25, minimax chooses 23 with zero gain and hybrid chooses 18. The largest ambiguous branches have five, three and four worlds respectively.

## Evaluation

Replaying the 120 Lens 022 bases gives 1,625 open targets and 9,658 world-target instances. In 165 cases minimax strictly reduces the worst branch at the cost of information gain. It asks 123 zero-gain questions.

The fresh set has one distinct five-edge base per labeled cube. Exclude the Lens 023 evaluation bases and any containing an original training base or the workshop base. Require at least two compatible worlds and select by a fixed digest independent of policy scores. This yields 1,064 tasks and 4,311 world-target instances. In 50 tasks minimax trades gain for a smaller worst branch.

| Rule | Resolved instances | Mean largest ambiguous branch | Mean residual bits | Zero-gain queries |
|---|---:|---:|---:|---:|
| Curiosity | 3,481 | 0.7801 | 0.1371 | 0 |
| Minimax | 3,397 | 0.7105 | 0.1503 | 50 |
| Hybrid | 3,481 | 0.7575 | 0.1400 | 0 |
| Coverage | 3,497 | 0.7650 | 0.1380 | 0 |
| Random expectation | 1,916.84 | 1.9275 | 0.4238 | 100.89 |

Each rule spends one query per fresh task. Means give each task equal weight, while resolved counts include every compatible world. The hybrid ties curiosity in coverage on this set, but resolves fewer instances on the original set (6,598 versus 6,774). All sets share an underlying cube family and their cases overlap. No claim of general superiority or model learning follows.

## Inheritance and scales

The [portable packet](question024.json) carries only the question. It cannot import answers, facts or instructions. The receiving visit must specify the same target. The linked Narratons record inputs and stage digests. Replay checks consistency without authenticating provenance.

Across depths 2–18, Lens 021 routes carry complementary copies of both endpoint addresses through adjacent layers with parity correction. All 17 intact paths deliver 57. Cutting the first boundary stops delivery in every case. This assumes known endpoints, intact complementary storage and lossless hops. It transports a question without reconstructing its origins or proving an answer.
