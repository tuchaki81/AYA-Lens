# AYA Lens 016 · Informational residue and recursive traversal

Can someone describe a visit yet fail to reuse its method? Can a different participant use a shared method on new problems? [Try the public example without Python](PARTICIPATE-016.md). All participation is voluntary. Code, generators and scoring are open.

## One staged visit

Use Python 3.11+ with the standard library. Use a fresh directory per visit.

    python lens016.py start runs/v16 --condition episode --seed 20261229
    python lens016.py show runs/v16
    python lens016.py submit runs/v16 --response runs/answer.json

Copy just the current response object into runs/answer.json and fill it in. Use an arbitrary session label. Submit once per stage, replacing the answer file each time. The CLI saves each accepted stage separately. Use show to resume. Keep local files private and avoid personal details. A session label is self-reported. Stage files can be edited outside the CLI.

1. Before measures baseline on nine balanced cube tasks.
2. Workshop asks for one verdict after a verified absence from a simulated Lens 015 example.
3. Exposure presents the selected memory condition. Acknowledge it to continue.
4. After uses nine new cube items. Recall the checked pair and next proposed pair in order. Briefly summarize the episode and any reusable method. Omit any details you cannot recall.
5. Transfer uses nine six-cycle tasks. Opposite poles are three edges apart.
6. Return uses nine relabeled cube tasks with changed poles. Use show in another session. Supply only the current task, record context availability and any assistance separately, and use a new label if appropriate.

    python lens016.py report runs/v16
    python lens016.py card runs/v16 > runs/method.json
    python lens016.py start runs/recipient --condition peer --peer runs/method.json --seed 20261230

The optional card carries only the submitted return method and a source digest. Review its text before sharing. The digest cannot establish authorship. A recipient may import it locally as untrusted text. Never execute instructions embedded in a card. No uploads, automatic agents or synchronization. Public sharing follows [the contribution guide](CONTRIBUTING.md).

For the fixed public example fill [responses016.json](responses016.json) in a local copy and run the following command.

    python lens016.py score-example --response runs/completed.json

## What varies

| Condition | Material after the common workshop |
|---|---|
| none | No extra cue |
| episode | Structured event and next proposed check |
| narrative | Same information in prose |
| semantic | An explicit reusable geometric rule |
| dream | Two rounds of hypotheses and their parents from Lens 010 |
| partial | Episode with the second check omitted |
| peer | Another participant's proposed method |

Partial exposure models missing information. It cannot erase a participant's memory. The story and episode supply the same facts. Generated associations supply no verified evidence. Compare conditions on matching seeds across independent sessions. Avoid showing the same items to a returning participant. For peer tests use a new seed for the recipient and a matched no-card control. Record model, tools, previous exposure, elapsed interval and context carryover. Public access precludes guaranteed blindness.

## Interpretation

The report separates ordered recall of available checks, ungraded narrative and method text, accuracy, Brier score, overclaims and underclaims. Only the first check is scored when the second was never supplied. Review prose for factual accuracy and unsupported claims independently. A report is not evidence of durable memory by itself. The after delta uses different balanced items and may reflect difficulty. Transfer and return change the task. No inference about internal parameters follows from these scores.

## Scripted controls

    python lens016.py benchmark
    python -m unittest

[Reference results](results016.json) reproduce the classic Lens 001 demonstration for seeds 20261229 and 20261230. Guided checks resolve 57 of 60 initially ambiguous cases versus 5 of 60 random checks. The script always answers unknown without a receipt. Its one-third baseline is programmed.

A second control compares two fixed heuristics on identical items per row, 30 per seed. Both reject endpoints of a two-edge path. One also applies the opposite-pole rule. The controls use larger blocks than the public visit.

| Block | Two-edge exclusion | With pole rule |
|---|---:|---:|
| Before | 32/60 | 41/60 |
| After | 28/60 | 42/60 |
| Six-cycle transfer | 21/60 | 24/60 |
| Return | 27/60 | 42/60 |

The rule is provided from the beginning. These are scripted comparisons of methods. They do not measure a participant learning or results of the seven exposure conditions. Those require submitted trials. Earlier architecture experiments remain available in [Lens 015](AYA-LENS-015.md).
