# AYA Lens 015 · Unified architecture

Can the workshop choose useful questions from its own suggestions? Anyone can examine the same evidence, propose a pair, compare strategies or challenge a result. Reading is welcome. No assigned sides, private keys or mandatory posts.

## Run a visit

Use Python 3.11+ from the repository root. The first command is a standalone example. The next two share a local history for one cube.

    python lens015.py
    python lens015.py --memory runs/team.db --ideas 12 23 --target 57
    python lens015.py --memory runs/team.db --ideas 25 --target 57
    python lens015.py --off dreams color --verdict unknown --confidence 0.85
    python lens015.py --benchmark
    python -m unittest

The example supplies ideas 12 and 23 unless memory, a feed or explicit ideas are selected. Inspect diagnostic.joint.next_pair. The first example proposes 25. If an independent check establishes absence, append --absent 25 to a subsequent visit. Use --observed for verified presence. Conflicting evidence aborts the transaction. No query runs against a hidden world during a normal visit.

## How the cycle works

1. [Lens 014](AYA-LENS-014.md) evaluates both the 013 control and the color branch. This reuses the cube family, associative dreams, path geometry, planning, nucleus and chromatic transport. Use --phase and --channels to change that transport.
2. Six inputs compete to suggest the next check. The gate names are ideas (source pairs), dreams (associative pairs), geometry (open paths), nucleus (derived pairs), color (derived and activation suggestions) and recall (reactivated history). --off removes named inputs from the final selection only. Upstream computations and shared ancestry remain visible. These are overlapping inputs, so their effects need not add up.
3. Discard decided pairs and the target. Freeze this pool for a two-query plan. Choose the plan that resolves the target in the most equally weighted compatible worlds, then minimizes total queries, then breaks ties lexically. Stop when another check cannot improve coverage. The unrestricted comparator uses all eligible pairs. Compare coverage before comparing cost.
4. The report shows who suggested the probe, each input alone, each omission and unique candidates. extra_solved and query_delta subtract the omission from the joint plan. Counts sum over compatible worlds. ICOER affinity uses the Lens 002 cosine distance and exponent 12 on nonempty binary candidate vectors. Agreement has no evidentiary weight. Source histories, joint-only proposals and disagreement audits remain in state.control.
5. Optional confidence is the probability that the submitted classification is correct, including unknown. Brier is the squared difference from correctness. A definite claim on an ambiguous target is an overclaim. An unknown answer on a determined target is an underclaim. The open protocol cannot establish blind performance or model training.
6. Each local SQLite visit stores a Narraton with its parent ID. The latest envelope is validated on return. This is local provenance, without identity authentication or remote synchronization. Keep one database per cube. Share only authorized data. Optional --memorial reads public contributions as proposals. Nothing posts automatically. See [contribution options](CONTRIBUTING.md).

## Reproduction and limits

[Published data](results015.json) cover 15 ambiguous targets across six compatible cubes from 13, 15, 24 and 37. These 90 cases are dependent. The first visit uses phase 2 and ideas 12 and 23. The return adds idea 25 without adding evidence. Compare omissions within each visit to isolate the final gate.

| Direct condition | Solved | Queries |
| --- | ---: | ---: |
| Unrestricted Lens 011 planner available in 014 | 90/90 | 122 |
| Joint first visit | 88/90 | 126 |
| First visit without color | 88/90 | 127 |
| Joint return | 88/90 | 126 |
| Return without recall | 88/90 | 126 |

Removing recall changed six return paths with unchanged aggregate coverage and cost. The unrestricted planner performed better. The two unresolved cases remained open. The benchmark also sends simulated answers through the Lens 003 mixed channel with seed 15000 plus the numeric pair. The simulator checks delivery against the sent symbol and stops on a mismatch. This check requires simulator access to the sent answer. No losses occurred in the first visit. The mixed run is a deterministic transport check.

In results, gains_vs_joint and losses_vs_joint count paired differences from the perspective of the named row. changed_paths counts different probe sequences. This edition connects selected existing mechanisms. Historical participant protocols, hardware and external model training are outside this cycle.
