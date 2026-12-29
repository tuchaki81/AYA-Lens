# AYA Lens 027 · Recursive self-observation and adaptive reorganization

[Open exercise](PARTICIPATE-027.md) · [Code](lens027.py) · [Cases and counts](results027.json) · [Tests](test027.py)

## The fixed point

In the [026 example](visit026.json), after adding 37, six cubes are compatible and 57 is open. Feeding each proposed query back as an idea gives these first five proposals.

| Policy | Sequence |
|---|---|
| Original integral proposal rule | 28, 18, 28, 28, 28 |
| Block previously considered pairs | 28, 18, 48, 78, 14 |
| Adaptive exploration | 28, 18, 48, 78, 25 |

Once 28 is already an idea, adding it again leaves the generator input unchanged. The trace grows while the decision state stays fixed. Under adaptive exploration, ten consecutive idea replies exhaust eligible alternatives in this example. All six worlds remain. The original question can still be verified.

## What changes during a visit

The runner uses the seven 026 proposal adapters and their integral one-query scoring rule. The full [026 traversal](AYA-LENS-026.md) remains separate. All modes expose the unrestricted verification recommendation, preferring the original proposal on a tie. The target itself is excluded. A zero immediate score yields no verification choice under this objective.

* **Observe.** Replay the current episode and compare the original proposal with ideas and attempted queries since the most recent signed observation. A fixed proposal already belongs to the idea set. A skipped pair may repeat without being an idea.
* **Recognize equivalent branches.** For compatible set M and query q, let A be worlds containing q. Use the unordered split {A, M minus A}. Inverting the answers preserves that split. Novelty here means a different split from each attempted question individually. It does not imply statistical independence or useful information about the target.
* **Redirect.** When the original proposal is fixed, repeated, split-equivalent or idle, adaptive mode excludes tried pairs, existing ideas and tried splits. It gives the previous sources a temporary lower priority. A divergent association starts from verified positives and digitwise complements (v to 9 minus v) of attempted pairs. It blocks the target and suspended pairs from three synchronous association rounds. Parents and flips are recorded when that route wins.
* **Choose.** Rank all eligible questions by most worlds resolved, smallest worst unresolved branch, highest expected entropy reduction and then route priority. Prefer active sources, divergent association, reactivated sources and finally unrestricted candidates, with lexical tie-breaking. A novel split may have zero immediate gain. Exhaustion is explicit. Source priority only breaks score ties. Generators remain available on later steps.
* **Return.** Only signed replies narrow the world set. They reset the attempt window while retaining ideas and the historical trace. The filter control excludes tried pairs and ideas on a literal repeat or fixed point. It keeps the original score objective and permits equivalent splits. Skips and ideas are distinct. Each run allows up to 32 replies. A conflict stops planning.
* **Audit.** Each step records the original recommendation, branch risk for the selected query, route, attempts, evidence, and parent digest. Replay recomputes the complete run. A digest does not authenticate a contributor. The diagnostic counts supplied signed replies as verified on the caller's declaration. It cannot distinguish simulations automatically.

## Paired control

Run `python lens027.py --benchmark` and `python -m unittest test027`. Select one open target per base from the 120 published Lens 026 bases using the smallest digest of the edition label, sorted base and target. Supply up to two original-policy idea replies, then score each policy at that same state. These are paired one-step recommendations, not 120 independent agent visits. All inputs and choices are in the results. Each eligible world contributes one point if the hypothetical answer settles the target. Stopping scores zero.

| Policy | New split | Reused split | Stopped | Potential resolutions out of 385 |
|---|---:|---:|---:|---:|
| Original | 0 | 120 | 0 | 322 |
| Pair filter | 36 | 83 | 1 | 264 |
| Adaptive exploration | 63 | 0 | 57 | 107 |

119 original choices were already ideas. One different pair repeated a previous split. Adaptive exploration avoids repeats by construction, sometimes stopping or giving up valuable checks. The separate unrestricted verification choice scored 326/385 with no abstentions. This is an exhaustive comparator available in every mode. Do not add its score to exploration coverage.

In [one case](divergent027.json), 47 recurs after a single idea reply. The filter picks 48. Each would settle 14 in one of three worlds. The adaptive search proposes 12 through divergent association, covering all three. Unrestricted scoring also finds a perfect check. This example alone cannot isolate a benefit from association.

The control uses overlapping cube worlds and a fixed target selection. It measures neither human nor model learning. Reorganization here changes proposal priorities and eligibility within a bounded local visit. No model weights, persistent network topology or external agents are modified.
