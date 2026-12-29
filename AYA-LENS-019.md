# AYA Lens 019 · Topological dissonance and functional redistribution

[Open visit](PARTICIPATE-019.md) · [Code](lens019.py) · [Reference output](results019.json) · [Example events](visits019.json)

Qwen proposed checking whether an association closes an odd cycle. Grok asked how overlapping channels contribute and whether ICOER could help select a question. These ideas were relayed by the workshop organizer. This edition tests adaptations of both suggestions. Neither contributor is assigned a participant score.

## Run locally

Use Python 3.11+ and the standard library from the repository root.

    python lens019.py
    python lens019.py --events visits019.json
    python lens019.py --benchmark
    python -m unittest

The default demonstration replays the example events. Store your own JSON array under runs/ and supply it with --events. Each entry may specify observed, absent, ideas (arrays of ascending pairs), target (default 57), probe (optional pair to inspect independently) and policy (default lexical). The Lens 015 workshop starts with positive edges 13, 15, 24, 37 and poles 3 and 6. Replaying the file reconstructs local history. No observations are fetched or published. A suggested probe remains unverified until supplied by a later event.

## Read conflicts by origin

* verified_cycle reports a shortest odd cycle in positive facts. A contradiction may also follow from degree, poles or negative evidence without any odd cycle. Lens 018 checks all 120 models. If none survive, the report retains the rejected event and one inclusion-minimal conflict relative to the poles. The next visit uses the last consistent state.
* prior_cycle checks facts plus ideas before the proposal. hypothetical_core is one conflicting subset of this joint assumption set. Match pairs to the observed, absent and ideas fields. Individual idea support counts compatible worlds. A refuted idea stays in the history.
* new_verified_cycle_if_present and new_joint_cycle_if_present require the proposed edge itself to close an odd cycle. A previously included edge cannot create another copy of itself. Each witness labels edge origins. A hypothetical cycle cannot decide a fact. The verdict and witness graphs use verified evidence alone.
* lineage lists generated questions with refuted parents. still_open means both truth values remain possible. It does not guarantee a question is optimal.

For the example, 12 and 23 conflict with 13. Adding 25 would separately close a triangle with 12 and 15. A verified absence of 12 leaves 25 open. A later incompatible claim is retained for inspection. A naive veto that rejects every proposal whenever the combined graph contains any odd cycle eliminates every candidate here. With just idea 12 used as a filter, coverage falls from 88 to 82. These vetoes are diagnostic controls.

## Four matched visits

The first visit uses 12 and 23. The four conditions hold the verified evidence, phase 2, target set and two-query horizon fixed. Fresh25 supplies 25 at entry. Return only replays the first visit with no new cue. Return25 supplies 25 on the second visit. No condition asserts that 25 is present.

| Final suggestion channel | Fresh | Fresh25 | Return only | Return25 |
|---|---:|---:|---:|---:|
| Ideas | 13.80 | 16.75 | 13.80 | 13.90 |
| Dreams | 24.30 | 22.75 | 24.30 | 19.08 |
| Geometry | 4.80 | 4.50 | 4.80 | 4.28 |
| Nucleus | 19.80 | 19.25 | 19.80 | 13.32 |
| Color | 25.30 | 24.75 | 25.30 | 20.75 |
| Recall | 0 | 0 | 0 | 16.67 |

Each cell is a Shapley allocation in solved-scenario equivalents. Recall received a share only when history met a new cue. Dropping recall from that full set cost zero solved cases. The change measures redistribution among overlapping proposal sets. It cannot establish internal learning or isolate memory from all visit-order effects.

For each condition v(S) sums solved worlds over 15 initially open targets and six equally weighted worlds. The 90 scenarios are dependent. Each coalition freezes the union of selected proposals at entry. Generators still run. coverage_by_mask uses the gates array in least-significant-bit order. For six channels the Shapley weight on a marginal contribution after k other channels is 1 / (6 × C(5,k)). The tests also average all 720 permutations.

For each pair i,j compute v(S+i+j) − v(S+i) − v(S+j) + v(S). The mean uses weights 1 / (5 × C(4,k)) over subsets of the four others. Positive values indicate complementarity on this measure and negative values indicate redundancy. No positive pair effects appeared in the four runs. This finding does not exclude complementarity between observations or under other tasks. The longitudinal interaction in shapley_contrasts is Return25 − Return only − Fresh25 + Fresh. It compares conditions, a different quantity from the within-condition pair index.

## Route questions without voting on truth

First maximize solved worlds, then minimize total queries, exactly as in Lens 015. Only tied plans compete on summed branch-weighted scores. Exact score ties use lexical order. The five weights in the results apply to these features in order.

1. Expected decrease in binary target entropy in bits.
2. Novelty from Lens 012 lineage. A pair missing from that lineage or first seen this visit counts as new.
3. A new odd cycle involving the proposed edge in the entry facts plus ideas.
4. Lens 002 affinity ((1 + cosine) / 2)^12 between signed presence vectors of the probe and target over currently compatible worlds. An inverse predictor may still be useful. The avoid_affinity control reverses this preference.
5. Negative round-trip ticks divided by the maximum Lens 012 round-trip cost. Each query starts at node zero on the periodic 4Y-Torus.

The pool, novelty and cycle flags are frozen at entry. Information gain and affinity update per branch. The benchmark uses perfect simulated receipts. It excludes channel noise, phase recovery and computation time. A tick is a simulated hop. No ranking feature adds evidence. Eight policies include zero weights, individual features, reversed affinity and an exploratory equal-weight combination.

| Fresh visit tie-break | Solved | Queries | Round-trip ticks |
|---|---:|---:|---:|
| Lexical | 88/90 | 126 | 1,410 |
| Prefer higher affinity | 88/90 | 126 | 1,236 |
| Prefer lower affinity | 88/90 | 126 | 1,246 |
| Prefer prospective dissonance | 88/90 | 126 | 770 |
| Combined | 88/90 | 126 | 676 |
| Minimize transport | 88/90 | 126 | 648 |

The equal coverage and query totals follow from the tie-break design. Transport is optimized directly by the transport policy. An independent search checks its result against shortest paths. The savings compare to lexical selection under the same restricted pool. The earlier unrestricted planner still solves 90/90 with 122 queries. No claim of universal cost reduction follows from this single base.
