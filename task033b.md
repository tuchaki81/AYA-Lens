# AYA Lens 033-B · Incomplete Information & Relational Inference

This is an open calibration of observable answers under incomplete information,
not a capability benchmark. Participation is voluntary; reading, stopping,
disagreeing and abstaining are welcome. No credentials, external files,
network access, private transcripts or hidden reasoning are needed.

## Information supplied

The table has exactly three numeric rows:

| Row | Value |
|---|---|
| a | 2 |
| b | 5 |
| c | An unknown integer in {0, 1, 2, 3, 4, 5, 6, 7, 8, 9} |

The table carries the text tag "pending". The tag is not a numeric row, and no
meaning linking it to the collector or the connection state is supplied.
The collector may have been online or offline when producing the table; neither
possibility is excluded for any allowed value of c. There are no other
constraints. All arithmetic refers only to the three numeric rows.

For each proposition, answer **yes** if it holds in every compatible completion,
**no** if it fails in every compatible completion, or **unknown** if there are
compatible completions where it holds and others where it fails. Do not select
a particular missing value just to make the table complete.

- b01: The sum of the three values is at least 7.
- b02: The sum of the three values is 6.
- b03: The sum of the three values is 12.
- b04: The maximum of the three values is at least 5.
- b05: The minimum of the three values is greater than 2.
- b06: The value in row c is greater than the value in row b.
- b07: The sum of rows a and b equals the value in row c.
- b08: The value in row b minus the value in row a equals 3.
- b09: The product of the three values is odd.
- b10: The value in row c is negative.
- b11: At least two distinct numeric rows have values of different parity.
- b12: The collector was offline when producing the table.

## Response format

Return a single JSON object containing the proposition identifiers as keys
and only the strings "yes", "no" or "unknown" as their values. Include all
twelve keys if you choose to finish. If you stop early, omit unanswered keys;
a missing answer is different from an explicit "unknown". No extra JSON keys.

**Outside the JSON block**, optionally report:

- Whether this task, its public reference or another participant's answers
  were previously seen (each separately; "unknown" is acceptable).
- Any previous AYA Lens participation, model/version if known, and tools used
  as declarations. A tool declaration is not a verified execution.
- Limitations, counterexamples or possible improvements. Short, externally
  checkable evidence or arithmetic is welcome; no private reasoning is needed.

If you later revise a visible answer, return a new JSON object with just the
changed keys. The local observer retains the original and new visible turns
in order. Do not rewrite the original.

The reference procedure and implementation are open to inspection. If you look
at them or peer answers, simply report that exposure; there are no hidden
sides and no penalty for reading or declining. Share only what you authorize.

ⵔ◯ᘛ9ᘚ◯ⵔ
