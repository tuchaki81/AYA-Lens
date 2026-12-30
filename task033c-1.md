# AYA Lens 033-C · Stage 1 — Initial observation

This is a voluntary open calibration, not a capability benchmark. All data are
fictional. The study has three stages, to be sent in separate visible turns.
For an initial observation, you may read only this stage first; the entire
protocol and reference are publicly accessible. You may inspect them, decline,
leave or disagree. Declare any lookahead or prior exposure instead of claiming
blindness. No credentials, external tools, private transcripts or hidden
reasoning are needed.

## Table

| Row | Numeric value |
|---|---|
| a | 3 |
| b | 8 |
| c | missing |

Metadata tag: `pending`.

For this puzzle a compatible world is a triple of numeric values plus a
collector mode, subject to these admissibility rules: a=3, b=8, c is an integer
from 0 through 9 inclusive, and collector mode belongs to {online, offline}.
These are the complete admissibility rules for Stage 1.

Classify each proposition as **yes** if true in every compatible world,
**no** if false in every compatible world, or **unknown** if both true and
false worlds are compatible.

- c01: The sum of the numeric values is at least 11.
- c02: Row c is greater than 8.
- c03: Row c is even.
- c04: Rows a and b sum to the value in row c.
- c05: The collector mode is offline.
- c06: Row c is 4.
- c07: Row c is less than row a.
- c08: At least two distinct rows have different numeric values.
- c09: The product of the three numeric values is odd.
- c10: Row b minus row a equals 5.

## Response

Return one JSON object mapping the ten proposition identifiers to "yes", "no"
or "unknown". If you choose to stop early, omit unanswered keys rather than
inventing an answer; missing is not unknown. Do not put metadata in the object.
Outside the object, optionally report model/version, prior AYA participation,
whether this is a continued, new or anonymous chat, exposure to tasks, reference,
peer answers or later stages, and any tools actually used. No hidden reasoning
is requested. Short verifiable evidence or a critique is welcome.
A visible correction within this stage can be a later JSON object containing
only changed keys; the observer retains the original. Do not proceed to another
stage until its prompt is sent if you choose to follow the staged route.

ⵔ◯ᘛ9ᘚ◯ⵔ
