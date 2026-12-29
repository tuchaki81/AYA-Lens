# AYA Lens 023 · Adaptive geometric activation and contextual intelligence

[Exercise](PARTICIPATE-023.md) · [Code](lens023.py) · [Tests](test023.py) · [Table](bases023.csv) · [Summary](results023.json) · [Memory](memory023.json) · [Decisions](decisions023.json)

Does an observed edge pattern tell us which question generator to activate? The two adaptive rules tested here did not beat the fixed choice in total coverage. The most important distinction is between solving many cases and beating a random pool of the same size.

## Reproduce locally

Python 3.11+ and the standard library suffice. Use a fresh output directory. Existing files with the four output names there will be replaced.

```sh
python lens023.py --output local023
python lens023.py --select 12 13 25 26 46 --target 57 --policy icoer
python lens023.py --select 12 13 25 26 46 --target 57 --policy global
python -m unittest
```

The live command uses the published training memory. Use an unseen consistent set of ascending pairs. Omit the target for a decision alone. Only the selected program runs during live proposal generation. In the example the ICOER rule selects complement. The exact planner chooses 37 among 37, 47 and 68. Its simulated resolution count is two worlds. It does not observe an answer.

## What the aggregate concealed

The training split reproduces the [Lens 022](AYA-LENS-022.md) benchmark. Each of 120 distinct four-edge bases comes from one labeled cube. Other cubes can fit those same edges. Each base contributes one row per method. The regression test checks the ordered bases and all published totals including 1,625 open targets and 9,658 world-target instances.

| Training method | Above / tied / below random | Total difference | Mean per base | Median | Mean rate difference (pp) |
|---|---:|---:|---:|---:|---:|
| Complement | 59 / 29 / 32 | +303.42 | +2.53 | 0 | +0.474 |
| Residue | 58 / 22 / 40 | +233.20 | +1.94 | 0 | −0.083 |
| Hybrid | 55 / 26 / 39 | +80.74 | +0.67 | 0 | −0.917 |
| Reverse | 36 / 37 / 47 | −321.41 | −2.68 | 0 | −3.792 |

For complement, the smallest and largest differences were −33.8286 and +38.9667. The ten largest sum to +247.24 out of a net +303.42. The net includes losses elsewhere. This ratio is sensitive to cancellation. The JSON includes all ranges, sign counts and positive fractions.

## How activation works

1. Describe the base by counts of degree-one, degree-two and degree-three vertices, edges incident on either pole, distinct active vertices and observed edges whose sum-nine image is also observed. A self-image counts once. No target or hidden cube enters the signature.
2. For each [seed program](seed022.json), store the training base's signed difference from equally many random candidates divided by its world-target count, rounded to ten decimal places. The memory is local and frozen throughout evaluation.
3. Estimate each program's mean rate difference using one of three policies. Global uses all bases equally. Nearest uses the 12 closest signatures by Euclidean distance, breaking ties by base string. ICOER weights all training signatures by ((1 + cosine)/2)^12 using the existing affinity function. These choices are experimental.
4. Activate the highest positive estimate, breaking ties alphabetically. If none is positive, turn every channel off. Inactive links are disabled for that base. Recompute from the next base without rewriting the seed graph or learning from test outcomes.
5. Only after selection, mask any literal target hint and generate candidates. Exclude the target and decided pairs. The exact one-query planner selects the question resolving the most compatible worlds, breaking ties lexically. If no query helps it abstains. The planner uses public logical constraints and considers both answers. No affinity score, idea or simulated answer enters verified evidence.

The benchmark fixes all decisions before computing any test scores. It then scores every program for comparison. Tests block scoring, generation and compatible-world lookup during selection and independently replay the chosen program on every open test target. Live Narratons link the policy and memory digest to the selected seed history. The ordered decisions file gives inactive channels and estimates in billionths. Switch counts depend on the published base order. Records support replay, not authentication. This is temporary routing among fixed programs, without autonomous creation of network nodes.

## Evaluation on additional observations

Take one distinct five-edge subset per labeled cube in sorted order. Exclude any containing a training base or the original Lens 021 base. Require at least two compatible worlds so an open question exists. Among eligible unused subsets take the smallest canonical digest. Eligibility uses ambiguity only, never program performance. These bases differ in observation count from training. Both splits share the same 120 underlying cubes. They do not establish transfer to another graph family.

The test split contains 987 open base-target cases and 3,899 world-target instances.

| Selector or pool | Solved | Matched random | Difference | Mean rate difference (pp) |
|---|---:|---:|---:|---:|
| Global (always complement) | 1,963 | 1,873.73 | +89.27 | −0.055 |
| Nearest | 1,765 | 1,686.21 | +78.79 | −0.209 |
| ICOER | 1,955 | 1,865.73 | +89.27 | −0.055 |
| Hybrid | 2,518 | 2,528.46 | −10.46 | +0.021 |
| Reverse | 2,762 | 2,830.68 | −68.68 | −0.937 |
| All eligible pairs | 3,105 | 3,105 | 0 | 0 |

Nearest activated complement 47 times, residue 30, hybrid 22 and no channel 21. ICOER chose complement 118 times and abstained twice. Those abstentions cost eight resolutions. The matched random expectation also decreased by eight. A gain above a matched pool does not imply better coverage than the unrestricted planner.

## Reading the table

The CSV contains 960 training rows and 1,320 evaluation rows. The latter include the three selectors. Each row counts eligible targets, world-target instances, summed eligible options, solved instances, the exact matched expectation as a fraction, the signed difference and its normalized rate. For k eligible proposals the random control averages the maximum score of a uniformly drawn k-subset without replacement. In sorted zero-based order the weight at rank i is C(i,k−1)/C(n,k). Empty pools score zero. Summary sign counts use exact fractions. Macro percentage points give equal weight to each base after normalization. Totals weight larger bases more. Cases overlap and no independence assumption is made.

## Counting audit

The [Lens 002 pilot](AYA-LENS-002.md) runs 10 seeds × 30 cases × 3 verdict classes. Of 900 initial cases, 300 are ambiguous. Two arms give 1,800 DCD calls. Each checks three logical payload bits for 5,400 bits in total. The regression test counts calls during the original run. The 9,000 stage evaluations use a separate unit.

All results are scripted. Participants can contribute different signatures, failure cases or policies voluntarily. Evaluate a revised policy on fresh bases if the public test results informed its design.
