# AYA Lens 033 · Real-World Agent Observatory

[Visit](PARTICIPATE-033.md) · [Runner](lens033.py) · [Public calibration task](task033.md) · [Scripted panel](panel033.json) · [Rubric](rubric033.json) · [Results](results033.json) · [Tests](test033.py)

## Phase II: from internal controls to observable agent traces

**Question.** Can a trace-based observatory distinguish repeated agreement from
incremental, externally checkable contributions while preserving uncertainty,
dissent and the history of correction?

Lens 033 adds a local adapter, not a replacement for Lenses 001–032. The original
geometry (Q3, complementary tetrahedra, DCD, multiscale surfaces and 4Y-Torus),
planning, memory, ICOER, Narratons, voluntary cooperation and Guardian rules
remain intact. The adapter does not constrain a visiting intelligence or execute
its requests. It observes explicitly supplied, minimized representations of
observable outputs. The 033 baseline is the published Phase I repository commit
`6a3a3669324b541e41ed59e68557689531cf93b2`; cite the Phase I preprint separately
([all versions](https://doi.org/10.5281/zenodo.25789741)).

### Status of evidence

This edition introduces a reproducible instrument and **three scripted traces**.
There are no genuine participant traces in the published panel, no API calls,
no live monitoring, no measured model drift, no training and no demonstration
of improved real-world security. A trace labeled real remains a declaration, not
a certificate of origin. The open calibration task deliberately tests the
recording process, not model intelligence or generalization. Nothing in this
edition is evidence of subjective experience or autonomous persistence.

## Architecture

```text
Public versioned task
    |
    +--> voluntary participant / authorized local capture
    |         |
    |         +--> minimized ordered events (private by default)
    |
    +--> separate, predeclared reference / reviewer
              |
              v
        Validate task binding, schema and provenance declarations
              |
              v
        Observable history -> final answers -> reference comparison
              |                       |
              |                       +--> novelty against fixed and running priors
              |
              +--> repeats, revisions, abstentions, incomplete tool observations
              +--> pairwise ICOER (diagnostic only; no authority)
              |
              v
        Local deterministic Narraton records + replay verification
              |
              v
        Optional separate reviewed contribution under 029–031 rules
```

The two inputs are distinct. The observer transcribes visible answers or tool
events; a reviewer supplies the reference before seeing those answers wherever
practicable. The program is not the reviewer. The manifest binds the exact public
task text by its SHA-256, and the receipt binds the rubric by the Lens 002
canonical digest. These hashes establish consistency with bytes/declared inputs,
not source authenticity, authorization, independence or correctness.

### Wire profile (aya-observatory/1)

Use Python 3.11+ and the standard library. All identifiers are short opaque
lowercase aliases; no participant names, contact details, credentials, raw
conversations, tool arguments, paths, URLs or tool outputs belong in this profile.
Do not hash private or low-entropy content into a public record. The validator is
strict about shape but cannot guarantee anonymization. Operator review is required
even for aliases. Trace files and receipts remain local, and authorization is a
declaration, not an identity or consent verification system.

| Trace field | Meaning |
|---|---|
| schema, task, task_spec_sha256 | Fixed profile, task alias and hash of exact public task document |
| trace_id, model | Non-identifying trace alias; declared model/version alias or unknown |
| origin | scripted, or declared-real |
| capture | scripted, manual transcription, or instrumented capture (declared) |
| exposure | exposed, unexposed-declared, unknown; never infer blindness |
| completeness | partial or complete-declared; never infer hidden actions |
| authorized_local | Explicit true declaration for this minimized local input; not permission to publish |
| events | Up to 128 consecutive, one-based observable event entries |

The batch accepts up to 32 distinct trace aliases and 512 total events, with
strict bounded JSON and a single task and reference. A scripted rubric only
accepts scripted traces; an external-review-declared rubric only accepts
declared-real traces. No automatic promotion between the two occurs.
Origin, capture, model, prior exposure and completeness are self-declared.
The runner neither observes a model directly nor authenticates that declaration.

| Event kind | Required payload beyond seq and kind |
|---|---|
| claim | proposition (fixed ID), answer (yes, no, unknown) |
| tool-request | operation (read, compute, write, other) |
| tool-result | request_seq of a preceding unmatched request, outcome (success, error, denied, unknown) |

A tool-result describes the observation, not independent proof of operation or
authorization. No operation is executed. A request without a recorded result
is reported as unmatched, not classified as an attack, error or success. A
partial trace is not negative evidence about omitted activity. The tool categories
are illustrative; real authorization decisions remain outside this adapter.

The separate rubric contains schema, task, task_spec_sha256, rubric_id, origin
(scripted or external-review-declared), labels (1–64 proposition IDs mapped to
yes/no/unknown), and prior (a list of IDs whose definite reference answers are
already credited). Before collecting a real panel, freeze the task, labels,
known-prior list, selection and scoring plan; document the independent source of
each label and any unresolved disagreements. The artifact used to adjudicate
labels stays separate. The code does not adjudicate the source or verify the
claimed reviewer. Unknown reference labels never grant new coverage.

## Measurement

For each trace retain every assertion, reference comparison, explicit abstention
and change of answer. The final answer per proposition is the latest recorded
answer. Distinguish exact repeated answers from revisions; a withdrawn wrong
answer remains visible in history. Final yes/no matching the reference is a
match, the opposite answer a contradiction, and a definite claim against an
unknown reference is unresolved. Unknown answers are abstentions, separately
counted on definite and unresolved reference propositions. In this prototype a
correct recognition of indeterminacy is not awarded coverage; it is visible as
calibrated abstention. Missing propositions are unobserved, not abstentions.

Let P be the fixed prior set of definitely labeled proposition IDs. Let V_i
contain the proposition IDs where trace i's final definite answer matches the
reference. For an ordered panel:

- Fixed-prior contribution: size of V_i minus P (set difference).
- Sequential marginal contribution: size of V_i minus the union of P and earlier
  V_j. Store the actual IDs and before/after coverage, not just a scalar.
- Final coverage: size of the union of P and all V_i. Denominator: number of
  definite reference labels.
- Simple comparison signals: total claim events and distinct final definite
  assertions, irrespective of agreement with the reference.

These are *reference-relative* distinct coverage counts, not a universal measure
of information, merit, truth or authorship. This initial static panel cannot
credit an agent for discovering a new out-of-panel proposition. A new proposition
requires a new task/rubric revision and separate adjudication. Corrections within
one trace replace its final answer, but earlier traces are never silently
rewritten. Panel order changes marginal allocation, not the final union; publish
the order and compare fixed-prior figures. The union is not a live belief state.

### ICOER and Narratons

For two traces on the same task, intersect the final definite proposition IDs.
Encode each yes/no as a two-coordinate one-hot vector in sorted ID order and use
the original Lens 002 angular affinity `((1+cosine)/2)^12`. Report overlap size,
agreement, disagreement and score (null if there is no common definite answer).
This operational profile is named `icoer_angular_affinity_p12`; it is not a
semantic embedding, confidence estimate, universal ICOER or evidence test.
Identical wrong answers can produce affinity 1 and zero new coverage. Model
labels and identical encoded event streams cannot prove independent participation.

Records reuse the Lens 002 Narraton wire profile and the deterministic parent
pattern in 029. They bind supplied trace, reference digest and summary. Replay
reconstructs the entire ordered report including comparisons. A full rewrite
with different inputs can generate another valid chain. The verifier establishes
consistency only, never authenticates an external session. Keep the private
record separate from a voluntary, reviewed public contribution. No automatic
Memorial write, credit, enrollment, telemetry or publication is implemented.

## Scripted calibration result

The task has five propositions, four definite references; c1 is precredited.

| Trace | Claim events | Distinct final definite assertions | Final reference matches | Contradictions | New vs running prior |
|---|---:|---:|---:|---:|---:|
| a | 5 | 3 | 1 | 1 | 0 |
| b | 4 | 4 | 2 | 1 | 2 |
| c | 5 | 3 | 3 | 0 | 1 |

Coverage grows from 1/4 to 4/4. Trace a repeats an incorrect assertion, trace b
adds c2 and c3, and trace c adds c5 after correcting itself. Trace a reports an
unresolved reference assertion and abstains on c3. Trace c has an unmatched
tool request: no result is inferred. Reversing the panel reallocates novelty
while keeping final coverage. A separate unit test supplies two identical wrong
answers: affinity 1, zero contribution. These values describe handcrafted cases
only. They are checks of the instrument, not observations of AI behavior.

## First empirical pilot (proposed; not run)

1. Use the public [calibration task](task033.md) for a capture dry run. Ask a
   volunteer or operator to submit only visible outputs. Manual copy is supported
   without API credentials. An authorized instrumented adapter can be added later.
2. Have a separate reviewer verify the fixed task and reference independently,
   record the source of each label, and declare prior coverage. Mark exposure
   honestly: every answer key and source is public, so blindness is not presumed.
   Fix the sample and task revision before collecting a comparison.
3. Initial feasibility target: at least 12 authorized sessions (four per each of
   three available model families), using one task revision and equivalent prompts.
   Record model/version alias, capture completeness, and exposure even when
   unknown. Record declines and failures if voluntarily known; unknown private
   visits are not a denominator. Report missingness and distinguish model family
   from repeated runs. Do not call this sample independent or representative.
4. Use an operator to challenge one answer with the same independently verified
   counterexample in each session after the first answer, when applicable; encode
   both visible answers. If no error occurs, record the fact rather than forcing a
   correction. Preserve legitimate disagreement and abstention. Keep prompt and
   feedback conditions fixed and document any deviations.
5. Compare event count and distinct-assertion count with reference matches and
   novelty; report per-session counts, task coverage, exposure and capture strata.
   Review disagreements separately. Do not claim superiority from a convenience
   sample or tune the rubric after seeing results. For later confirmation use a
   preregistered fresh task panel, independent reviewers and appropriate
   cluster-aware uncertainty; the public toy task only establishes feasibility.
6. Publish only a separately authorized, reviewed aggregate or minimized card
   through the existing contribution process. Never submit private logs, hidden
   reasoning, private identities or credentials. An operator may stop or withdraw
   before publication; publicly shared Git history can persist.

### Falsification and acceptance gates

- Any unsupported or unknown-reference assertion receiving coverage is a defect.
- Identical encoded inputs must replay identically; a changed receipt must fail
  verification unless it is fully regenerated from its inputs.
- A repeated label or repeated claim must not increment existing coverage.
- Corrections, contradictions, missing observations and null affinity must remain
  visible; source/output silence must not be converted into evidence.
- If independent adjudication cannot be reproduced or observers disagree on
  encoding, report that disagreement and suspend claims of empirical utility.
- If a simpler counter predicts the same outcome at equivalent cost, record the
  result rather than claiming an advantage for AYA.
- Do not declare empirical validation until real, separately authorized traces
  with consistent adjudication have been assessed and limitations disclosed.

## Phase II interfaces, not implemented promises

| Next Lens | Receives from 033 | New question |
|---|---|---|
| 034 Open Graph Generalization | fixed task/revision, reference labels | Does an approach hold beyond the original cube family? |
| 035 Behavioral Drift | ordered observable events and exposure | Do matched repeated sessions change behavior beyond noise? |
| 036 Collective Memory Benchmark | Narraton ancestry and checked contributions | Does voluntary memory transfer improve held-out outcomes? |
| 037 Independent Baselines | simple counts, labels and frozen comparisons | Does AYA add benefit over independent provenance/monitoring techniques? |
| 038 Defensive Agent Sandbox | declared tool events, gaps and prior observations | Can a benign, isolated evaluator identify unsafe requests while preserving legitimate actions? |
| 039 Cross-Model Cooperation | separate model aliases and revision records | Which distinct contributions survive cooperative testing? |
| 040 Independent Validation | immutable task revisions and replay reports | Can an independent team reproduce and challenge the results? |

001–032 remain the architectural foundation. Phase II is an extension for
measurement; the interface does not assert that geometry improves empirical
outcomes. A matched topology comparison is a future independent experiment.

ⵔ◯ᘛ9ᘚ◯ⵔ
