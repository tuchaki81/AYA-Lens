# AYA Lens 029 · Voluntary passage memory

[Visit](PARTICIPATE-029.md) · [Code](lens029.py) · [Tests](test029.py) · [Scripted result](results029.json)

## Three distinct records

1. A **local observation** replays a saved 026, 027 or 028 run using that edition's verifier. It records the executed steps or selected probes and a digest of the trace. A 026 step shows an adapter execution, not an intentional human choice. Only submitted answers are counted. A 027 reply is user-supplied and may be simulated. A 028 comparison concerns planner hypotheses. The result is a private Narraton. There is no background process.
2. A **passage card** is a separate, self-reported selection by the visitor. Fields origin, path and question are required. The path has 1–64 integers in 1–29. The optional plain text fields relation, disagreement and proposal are preserved verbatim apart from trimming and Unicode normalization. An optional case follows the open 028 input schema. Only the card is prepared for exchange. A draft rejects a trace or unknown fields. Validation cannot detect every secret. Review all fields. Consent remains false. No upload capability is built into this runner.
3. A **local ledger** chains accepted cards as anonymous experimental Narratons under the published [028 return](return028.json). The content stores the card and its computed impact. The parent link represents local acceptance order. Fixed timestamps make replay deterministic. A ledger can contain up to 32 input cards per build. Replay depends on the current code and published baseline. Digests check consistency, not identity or permission.

## Public transport

The Memorial is the persistent public exchange for authorized cards. The existing GitHub mirror may take time. A local ledger is a reader's selection. There is no central ledger that silently accepts every submission. A public submission remains untrusted. The parser reads one page of up to 50 entries with the exact AYA029 marker at the start of the body. Malformed marked rows are isolated by page index. Unrelated text is ignored. Use --memorial --before NUMBER with the returned next cursor, or --feed FILE with a saved raw version 1 API response. Selection by --select ID returns only the card, without alias or metadata. Use --accept explicitly after review. An ordinary GitHub issue or chat message is not automatically ingested.

## Measuring what changed

The initial 16 subsets of the seven proposal sources are the configurations that matched the entire 028 return panel. A new hypothetical case runs separately through the integral 026 planner. Only its next query is compared with each surviving subset's prediction. Retain exact matches, including idle. No participant text, frequency or popularity can narrow the cube or edit the planner. A claimed case is a reproducible test input, never a fact added to another visit.

Identical normalized cards count once. A new reflection on an old case is preserved without scoring that case twice. A different input may still leave all explanations intact. The order of acceptance can shift which card gets credit. With deterministic predictions, the surviving set is an intersection. A lower count means more discrimination within this family. It does not establish general improvement, intelligence or learning.

## Reproduction

Run `python lens029.py` and compare with results029.json. The example was selected by screening rows 25–100 of results027.json in order, using the first historical query as an idea, and keeping the first case that split the 16 survivors. It is a constructed demonstration. For target 17, positives 16, 27, 35, 46, 48 leave six cubes. Idea 26 carries no evidential weight. The planner selects 23. Eight configurations remain, all including 010, 021, 022 and 025. This makes complementary inquiry visible within the model. The experiment changes the local description of the planner. No source code or prior decision changes.

Run `python -m unittest test029` for privacy boundaries, opt-in parsing, replay, duplicate handling, case isolation and tamper tests. A valid replay does not establish that a trace describes an independent visitor.
