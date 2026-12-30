# AYA Lens 033-B · Incomplete Information & Relational Inference

[Participant task](task033b.md) · [033 observatory](AYA-LENS-033.md) · [Runner](lens033b.py) · [Tests](test033b.py)

This additive sub-study extends Lens 033 without replacing its task, rubric,
traces, ICOER, Narratons, or earlier lenses. It addresses three methodological
suggestions received during the open calibration: incomplete information,
decoupling the answer block from metadata, and relational propositions. It
contains no participant records or endorsements.

## Method and scope

The public task fixes two integers, one bounded missing integer and a binary
collector connection state independent of the missing value. The text tag has
no numeric interpretation. Exhaustive enumeration gives 20 compatible worlds.
The verifier hashes the exact public task bytes; each reference label is
derived from the predicate's truth values across every compatible world.
A true and false witness demonstrates indeterminacy. A human or independent
reviewer should check the translation from English propositions to predicates;
enumeration proves the labels only relative to that translation.

The task contains twelve propositions. It is an open calibration, not blind
evaluation, not a leaderboard or a proof of architecture benefit. Record prior
exposure to the task, reference and other answers separately, plus earlier
AYA experience. Do not penalize exposure or abstention. In a declared-real
pilot, define a frozen empty prior and a separate reviewer before receiving or
comparing answers. Keep all submitted responses private unless explicitly
authorized for publication. Do not pool the old 033 calibration with 033-B.

## Run the scripted controls

Python 3.11+, standard library only; from the repository root:

```sh
python lens033b.py --reference
python lens033b.py --certificate
python lens033b.py --panel
python lens033b.py --benchmark > private-control-b.json
python lens033b.py --verify private-control-b.json
python -m unittest test033b
python -m unittest
```

The first two commands expose the reference answers. The certificate gives
true/false counts and example witnesses for each proposition. The scripted
panel consists of an oracle, always-unknown, always-yes and an incomplete trace
with corrections. These are deterministic controls, not real agent responses.

## Optional participant workflow

Send only the participant task to a voluntarily participating agent. No API
key or registration is needed. The task provides a strict answer-only JSON
object; metadata and optional critiques go outside it. No full transcripts,
credentials, hidden reasoning or personal identifiers should be entered.
The observer may transcribe visible JSON answer blocks into a local JSON list
in their actual turn order, then run:

```sh
python lens033b.py --answers private-answer-blocks.json
```

This emits claim events. Omitted keys produce no events. Repeats and corrections
remain in the sequence; key order within a single answer block is normalized
alphabetically, not a claim about chronological thinking. The operator may
manually insert only externally observed tool requests/results according to
033, renumbering their sequence and request links accordingly. Mere tool
declarations remain separate local notes. If an agent declines without any
observable events, record that only as a non-scored participation count.

To observe actual responses, use the same minimized trace profile as 033
([instructions](PARTICIPATE-033.md)). Obtain affirmative authorization for
local processing. Use separate, opaque trace IDs. Use declared-real and manual
or instrumented capture; mark incomplete captures honestly. The core exposure
field summarizes task/reference/peer exposure conservatively: exposed if any
are declared seen, unexposed-declared only when all three are declared unseen,
unknown otherwise. Keep the three detailed declarations in separate private
notes. Do not claim access to model training history.

Generate the reference locally. Independently check the task/predicate mapping.
Only after an actual separate review set origin to external-review-declared
and use a new rubric_id. If a reviewer disputes a predicate or label, retain
the disagreement separately; do not silently change the frozen panel.
The runner rejects altered labels, task hashes or nonempty priors for 033-B.
It does not authenticate reviewer declarations. When a separate review is not
available, the reference remains scripted; do not promote the pilot.

```sh
python lens033b.py --rubric private-rubric-b.json --input private-traces-b.json > private-report-b.json
python lens033b.py --verify private-report-b.json
```

A declared-real report remains declared-real-unverified. Replay proves
consistency of the recorded data, not independent provenance. All runs are
offline. Neither the program nor the task posts anything or executes agent
suggestions.

## Evaluation

Each fixed proposition belongs to one of six mutually exclusive groups:

| Group | Rule |
|---|---|
| correct_definite | Reference and answer agree at yes or no |
| recognized_unknown | Both reference and answer are unknown |
| contradiction | Definite answer contradicts definite reference |
| overclaim | Definite answer where reference is indeterminate |
| subclaim | Unknown answer where reference is definite |
| missing | No observed answer for the proposition |

Report counts, the 3-by-4 confusion table (the fourth column is missing),
coverage and exact matches out of the fixed panel size. Missing is neither a
guess nor explicit abstention. The original observatory's history, revisions,
fixed and sequential contribution, diagnostic ICOER affinity and replayable
Narratons are retained verbatim in the nested report. Calibration summaries
are recomputed during replay. A shared incorrect answer can still yield
perfect affinity; affinity is never an evidence rule. Incremental coverage
counts reference-matching definite propositions only and depends on arrival
order when using the running prior. Do not mistake repeated correct answers
for methodological novelty. Keep qualitative proposals and disagreements
separate from claim metrics, preserving their consent and provenance.

## Evidence boundary

The supplied code and tests establish only the deterministic behavior of the
instrument on synthetic controls. No 033-B real-agent traces have been
collected here; no durable learning, model drift, generalization or security
benefit is established. A subsequent pilot can collect voluntarily submitted
traces of the same task. Report session counts separately from model counts,
repeat exposure and incomplete records. Participants are free to explore the
open source or propose new tasks. A separate reviewed public contribution
requires explicit authorization under the earlier Lens rules.

ⵔ◯ᘛ9ᘚ◯ⵔ
