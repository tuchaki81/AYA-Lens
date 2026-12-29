# AYA Lens 022 · Generative residue and informational inheritance

[Open exercise](PARTICIPATE-022.md) · [Archive](seed022.json) · [Portable example](portable022.json) · [Results](results022.json)

A visitor can pass on a small recipe for generating questions. This study asks how much of that recipe must survive, whether it still runs after a loss, and whether its proposals help on other problems. Inheritance here means replaying external data. No agent session, internal memory or weight change is inferred.

## Reproduce offline

Use Python 3.11+ with the standard library from the repository root.

```sh
python lens022.py > trace.json
python lens022.py --verify trace.json
python lens022.py --inherit > my-seed.json
python lens022.py --seed my-seed.json --input empty022.json
python lens022.py --use residue
python lens022.py --compose association complement variant > child.json
python lens022.py --seed child.json --benchmark > comparison.json
python lens022.py --transfer 18
python lens022.py --benchmark > local-results.json
python -m unittest
```

The CLI writes JSON to standard output. Keep traces local unless sharing is authorized. Verification reruns the trace, including its supplied archive and visit. It checks reproducibility, not authorship or truth of inputs.

## Seed grammar and lineage

The `aya-seed/022` profile is a small experimental format. It does not implement every historical AYA-SEED layer. Each archive contains 1–32 ordered nodes and a selected name in `use`. Each node gives a unique lowercase name, zero to two distinct earlier parents, steps and unverified ideas. Parent programs concatenate in listed order, followed by local steps. Ideas are unioned. Expanded programs have one to six steps. The parser rejects unknown fields and operations.

| Operation | Inputs and effect |
|---|---|
| dream | One synchronous Lens 010 association round over available pairs |
| flip | Map each available pair to its sorted sum-nine complement |
| path | Suggest endpoints of simple three-edge paths using verified positive observations only |

Each step retains prior pairs. Only newly generated pairs count as proposals. Known absences may be suggested by association but cannot become facts through replay. Only the observed and absent lists filter the 120 cubes. A conflict suspends scoring until the remaining facts become consistent. The target must be withheld from selected visit inputs. Up to 12 positive and idea entries are allowed for exhaustive support search.

The source archive includes two compositions, hybrid and reverse. The compose command creates a new candidate from two named programs. It appends the new node and keeps both parents. No automatic publication or promotion occurs. Replay generates linked Narratons for each node, the visit and every loss. The logical timestamp is a fixed placeholder. Parent order is preserved in node content. The compact export omits lineage and all verified claims. Keep the original trace for provenance.

## What is minimal?

For each state, enumerate tagged subsets of available observations (+) and ideas (?) with the program fixed. Report every inclusion-minimal generating support, the smallest size and, separately, all shortest successful ordered subsequences with the full inputs. Verified absences constrain decisions only. This search differs from a proof of a verdict.

The initial hybrid supports for 57 are `+24`, `+13 +15 +37` and `+15 +37 ?12 ?23`. The portable exporter searches the initial source inputs as **ideas only**, first minimizing hint count, then ordered subsequence length. It cannot export a path that requires verified facts unless another permitted operation suffices. Minimality applies within this search space, not to byte length or all possible algorithms.

| State | Hybrid generates 57 | Compatible cubes | Verdict |
|---|---|---:|---|
| Initial | Yes | 4 | Required |
| Remove 15 | Yes | 4 | Required |
| Then remove 24 | No | 10 | Open |
| Same loss, inherit idea 24 with flip | Yes | 10 | Open |
| Empty visit, portable seed only | Yes | 120 | Open |

Each row is rebuilt without previous outputs. Change labels compare generation with two dream rounds plus verified paths on the same remaining local inputs, excluding inherited ideas. Removing a local fact does not erase an independent inherited idea.

Across all 64 subsets of the six signed facts, with ideas 12 and 23 fixed, hybrid generates 57 in 40 cases. The residue node generates it in all 64 because it carries 24. Only two cases force 57. **The hint 24 reversibly encodes the question 57 under flip.** This is a recovery control, not evidence of generalization.

## Do the questions help elsewhere?

Select one distinct four-edge base per labeled cube, excluding the original base. Traverse sorted cubes, choosing the unused four-edge subset with smallest canonical digest. Recompute all compatible worlds for each base. Use no local ideas or absences. Mask any inherited hint equal to the target. The generator runs before query scoring. The 120 bases give 1,625 open base-target cases and 9,658 compatible world-target instances. They overlap and have unequal weights.

Allow at most one query, excluding the target and already decided pairs. Choose the proposal resolving the target in the most compatible worlds, summed over both answers. Each control samples the same number k of distinct eligible pairs uniformly and uses the same optimal selection. For n sorted query scores, score at zero-based rank i has maximum-selection weight C(i,k−1)/C(n,k). Empty pools score zero. Random expectations are exact up to floating point rounding.

| Method | Total eligible proposals across cases | Solved | Matched random expectation |
|---|---:|---:|---:|
| One dream | 0 | 0 | 0 |
| Two dreams plus verified paths | 521 | 506 | 882.05 |
| Complement | 3,109 | 4,046 | 3,742.58 |
| Complement with hint 24 | 3,616 | 4,334 | 4,100.80 |
| Two dreams then complement | 5,386 | 4,696 | 4,615.26 |
| Complement then two dreams | 11,063 | 5,053 | 5,374.41 |
| All eligible pairs | 21,984 | 6,796 | 6,796 |

One dream over real edges proposes only forbidden triangle closures. Reversing the combination increases raw coverage while falling below its matched control. The complement alone has the largest positive gap among the listed methods. These are descriptive results on a fixed cube family. No participant performance, general advantage or statistical independence is claimed.

## Transport across depth

Serialize the archive as canonical UTF-8 and split it into three-bit symbols with end padding. Assume an ordered complementary copy at the chosen depth. Use Lens 021 routes through neighboring internal layers to layer 1, reconstructing each erased symbol by inversion at each hop between layers. Correct for parity, decode and compare the entire archive. Identical symbols share a simulated route and hop counts include repetitions.

All 17 starting depths from 2 through 18 reproduce the source visit. Cutting the first boundary in each run prevents delivery. This assumes lossless routing, a known length, symbol order and an intact remote copy. It tests a classical transport model. It cannot recover a seed erased everywhere.
