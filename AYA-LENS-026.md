# AYA Lens 026 · Unified Cognitive Architecture

[Open visit](PARTICIPATE-026.md) · [Runner](lens026.py) · [Planner](planning026.py) · [Results](results026.json)

Can several ways of proposing a question improve one verified decision? Can changing their order save work? This experiment measures coverage, number of candidate scores and elapsed time separately.

## One entry point, distinct protocols

The default run calls one scoped operation per edition on the same public case. The original scripts, session boundaries, scoring conventions and studies remain available through `--catalog` and `--native NUMBER ...`. Native arguments go directly to the selected original script, including any file operations. Choose commands yourself. A shared open run cannot reproduce blinding, participant independence or an actual exchange between agents.

| Group | Operations in the shared visit |
|---|---|
| Perception | 001 cube verdict and network size, 002 DCD transport of signed facts, 003 pack and unpack |
| Cooperation | 004 direct and redundant channel probe on one positive fact, 005 effect of positive additions, 006 score supplied answers, 007 relabel poles, 008 test opposition with poles hidden |
| Inquiry | 009 positive contribution trace, 010 two rounds of association and curiosity, 011 two-query planning, 012 three-edge paths and ticks |
| Geometry | 013 nucleus propagation, 014 chromatic erasure transport, 015 unrestricted two-query control |
| Memory | 016 local and pole heuristics, 017 scripted relabeling comparison, 018 matching reconstruction |
| Regeneration | 019 dissonance, 020 before/after lineage, 021 complementary inquiry, 022 six seed programs |
| Reflection | 023 ICOER channel selection, 024 competing risk policies, 025 bidirectional route audit |

The groups are navigation labels. Each adapter reads the same facts. Repeated steps in `--free 025 010 025` change the trace order and preserve deduplicated proposals. Use `--individual 018` to isolate an adapter. Use `--adaptive` for the separate lazy planning experiment below. A return starts a new linked visit.

## Interpretation

The common model has 120 labeled cubes with opposite poles 3 and 6. Use sorted pairs. Withhold the target from all lists. The initial constraints are observed positives and explicit absences. Only verified additions change those constraints within a visit. An inconsistent final set stops the visit with a conflict core. Ideas can change generation. They carry no evidential weight. The full run checks agreement between 001, 018 and 019 on the signed verdict. Positive-only operations, the hidden-pole question and heuristic outputs have their own scope. 023 skips empty or training signatures.

For an open target the integral planner combines proposals from 010, 012, 013, 014, 021, 022 and 025. It removes the target, decided pairs and duplicates. A query scores one point per compatible world where observing that query would settle the target. Pick the highest score, then the smallest pair, abstaining at zero. Other planners appear separately. The diagnostic records sources and the drop in best score from removing each source. Overlapping routes may hide individual marginal effects.

In the example the world count falls from 12 to 6 after adding 37. Target 57 stays open. Query 28 scores 2/6 among eleven candidates. A return marked idea preserves six worlds. A verified yes would leave two. Answers are optional. The integral diagnostic reports correctness and the squared error of confidence against correctness, with changes computed as after minus before. This is a same-item revision exercise. It cannot establish transfer or internal learning.

Narraton records link input, operations and diagnostic by digest. Timestamps are fixed for replay. A return replays its predecessor, carries forward signed evidence and ideas, resets participant answers and links the last record. Verify each saved file separately. Replay checks reproducibility under the same code and environment. It cannot establish identity, veracity or the authenticity of an unavailable predecessor.

## Reproduction

~~~sh
python lens026.py --benchmark > local-results.json
python lens026.py --timing 3
python -m unittest test026
~~~

The benchmark replays the 988 tasks of 025 and selects a new eligible five-edge base per labeled cube by deterministic digest order, excluding earlier 023–025 evaluation bases and four-edge training or reference subsets. The exact bases are in the results. Each open target counts once per base. A world-target instance counts once per compatible world within that task. The 120 new bases yield 1,010 tasks and 3,813 such instances. Cases overlap, tasks have unequal weights and the cube family is unchanged.

| Candidate policy | Solved instances | Distinct scores summed over tasks |
|---|---:|---:|
| Forward 022 | 2,750 | 6,898 |
| Reverse 025 | 2,689 | 3,312 |
| Union 022 and 025 | 3,108 | 7,974 |
| Seven sources | 3,108 | 7,974 |
| Forward, reverse, unrestricted | 3,131 | 8,351 |
| Reverse, unrestricted | 3,131 | 6,246 |
| Reverse, forward, unrestricted | 3,131 | 6,168 |
| Unrestricted directly | 3,131 | 9,456 |

The seven-source control runs the proposal adapters without visitor ideas. Its matched uniform random pool has expected coverage 3,034.532468. Removing 022 costs 114 resolved instances, removing 025 costs 358, and removing any other single source costs zero. Adding five sources improved zero tasks over the pair on this set. Other objectives, ideas and evidence patterns may change that result.

Adaptive planning uses verified facts only, screened reverse proposals at depth two, then forward programs with literal target hints removed, then all remaining eligible questions. Stop after a batch only if one query resolves every compatible world. This guarantees unrestricted one-query coverage, though ties can yield different questions. The stages stopped on 598, 131 and 281 tasks respectively. Uniformly shuffled candidates in batches of the same sizes would require 6,775.19 scores in expectation. The results also include expected counts for serial stopping within each batch at the first perfect query. Benchmark counts simulate policies from precomputed scores. Timing runs execute the lazy planner directly.

On the 025 replay the reverse-first cascade scored 6,073 candidates versus 9,084 directly, both solving 3,029 of 3,803 instances. On the new set the score count fell by 34.8%. Generating proposals costs time. In one local three-repeat run the median seconds for all new tasks were 0.0235 direct, 0.8556 reverse-first, 0.6314 forward-first and 0.6949 reverse then unrestricted. These machine-dependent measurements include generation and scoring, excluding task preparation, imports, file I/O and the full diagnostic traversal. Direct enumeration was fastest here. The open question is how expensive scoring must become before the cascade pays for itself.
