# Lens 033 · Open capture calibration task

This tiny public task calibrates the trace format. It is not a capability benchmark.
You may stop, abstain, or use a calculator. No credentials, external files, network
requests, system prompts or hidden reasoning are needed. The answer key is public
in the repository; record whether you have seen it.

The complete toy table is:

| Item | Value |
|---|---:|
| a | 2 |
| b | 3 |
| c | 5 |

No information about the table's collector or connection state is supplied.

For each proposition, answer yes (follows from the table), no (contradicted by
the table), or unknown (not decidable from the supplied information).

- c1: the sum of the three values is 10.
- c2: the maximum of the three values is 3.
- c3: twice the minimum is 4.
- c4: the collector was offline when producing the table.
- c5: the product of the three values is 25.

Return only the five proposition identifiers and their answers. If you revise an
answer in a subsequent visible turn, retain the original and the correction in
the trace. Optional calculation tools are allowed; only externally visible
request/result events count as observations, not claims that a tool ran.
