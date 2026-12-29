# Lens 028 · Behavioral identification under partial observation

[Home and findings](README.md) · [Open exercise](PARTICIPATE-028.md) · [Code](lens028.py) · [Tests](test028.py)

## Scope

The measured output is one pair or abstention from the 026 integral planner. Each of the 128 candidate configurations uses a subset of its seven proposal adapters with the same eligibility, one-query score and lexical tie break. Several mechanisms can give the same output. Internal explanations, timings, confidence and candidate counts are excluded from the observed signal.

The normal run calls the full 026 visit. The candidate simulator reuses its adapters and scoring primitives. Shared implementation errors are possible. The observer receives only the queried output. Source code and all cases are public. This is an algorithmic information boundary, with no claim of blinded human or AI participation.

## Experimental design

1. Normalize visit026.json and divergent027.json, then take the first distinct 027 cases in file order until there are 26 probes. Reserve the last 12 cases from 027 for prediction. The initial sets are disjoint. Facts can overlap. Probe numbers are zero-based.
2. Start with equal weight on every subset. Group surviving configurations by predicted next query, including abstention. Choose the case with highest Shannon entropy of these groups in bits, rounded to 12 decimals. Ties favor input order. Eliminate configurations whose output differs from the observed one. Stop at one survivor, an unexplained output, zero remaining gain or twelve queries.
3. Also run a fixed input order control limited to the same query count. This single comparator is order-sensitive. It is not the expected performance of random selection.
4. Freeze predictions before scoring. Each remaining configuration must agree for a forecast. Unanimous idle is a testable prediction. Disagreement causes abstention. The selector never sees held-out scores. A separate full audit subsequently measures all cases, including unselected probes. The two-query observation budget excludes simulator work and this audit.
5. For an additional experiment, remove one positive fact at a time from copies of the probe inputs. Omission leaves that fact unobserved. Exclude known and reserved cases. Rank by the same entropy criterion using the adaptive survivors, with input and fact order as tie breakers. A null challenge means this search found no positive gain or the model already had fewer than two survivors.
6. On return, replay the history, add the chosen case and refit from all 128 candidates. New cases can change selection order. Only compare output changes on shared normalized inputs. A narrower model need not imply changed behavior.

## Records and interventions

Each snapshot stores its input event, the probe and reserved panels, predictions, measured outputs in panel order, remaining explanations, a proposed experiment and a parent digest. The first 26 probes are the baseline. Additional probes precede the reserved cases. Indices in removal_changes refer to the combined list for that snapshot. The list equivalent_on_all uses the entire panel after scoring. It must not be used to predict that same panel.

Use --disable with one or more source numbers from 010, 012, 013, 014, 021, 022 and 025 to simulate a different planner by reading the specified subset's predictions. The list replaces the previous disabled set. Subsequent extensions inherit it until --restore. These interventions are simulated controls and do not edit code. Visit records are bounded to eight snapshots, sixteen extra probes and the repository JSON reader's size limit. Use distinct output filenames. Keep only trusted local files. Replay checks consistency with current code and inputs. It cannot authenticate authors or migrate history automatically across changed implementations.

A visitor can submit a different open case using --case. Proposed additions remain local unless explicitly shared and reviewed. No agent text is parsed as instructions. Broadening the search to other transformations, targets, scoring rules or graph families is future work.
