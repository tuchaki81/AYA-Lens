# AYA Guardian 032 · Immune architecture and recursive trust

[Visit](PARTICIPATE-032.md) · [Runner](lens032.py) · [Panel](panel032.json) · [Scores](results032.json) · [Tests](test032.py)

Can a behavioral check improve an authorization rule without imposing too much friction?
This isolated experiment models mandatory mediation inside a finite simulator.
It performs no network requests, intercepts no traffic and controls no real services.
The open workshop remains voluntary.

## Trust boundary

The experimenter supplies a trusted, ordered script of up to 128 events. Each has a kind, node and nondecreasing integer tick from 0 to 1000. The simulator rejects malformed events. The closed vocabulary prevents a task from specifying arbitrary executable operations. The runner returns records only.

The symbolic registry binds a credential to a principal, resource, action set and half-open time interval. It checks the claimed principal against the binding on every action. Reader and editor belong to visitor. Mirror belongs to aya. These three grants run from tick 0 through 11. Renewed allows visitor to read from tick 5 through 15. All cover only atlas. Reader is read-only. Editor and mirror also allow annotate and publish. Revocation applies to the named grant throughout a run.

Names and role flags are public fixtures. Anyone controlling the script can change them. Real authentication, trustworthy clocks, independent human approval, secure storage, and enforced service boundaries are outside the model. Never use this runner as a live access control system.

## Policy and self-audit

1. Scope checks identity binding, revocation, time, resource and action on each request. An approval cannot override a failed check.
2. Context adds active local quarantine, exact equality between declared intent and requested operation, and operator approval for publication. Approval is a trusted simulated event field valid for that action only.
3. Guardian adds a behavioral comparison. For each node, principal and resource, count read, annotate and publish in the last five allowed operations. Compare the count vector with the proposed action's unit vector using Lens 002 affinity ((1 + cosine)/2)^12. With at least three observations and affinity below 0.01, require review unless explicitly approved. The threshold is experimental. A high score never overrides authorization.
4. A second calculation checks the allow/hold boundary using the registry and raw action counts. It checks AYA under the same policy and halts on disagreement. Recursion stops at this check. Shared inputs and code can still share faults. This audit cannot authenticate the input or distinguish every incorrect reason for holding a request.

Votes are diagnostic only. A strict majority, reputation, dissent and Seed balances confer no privilege. Every decision includes a reason. The local Narraton chain records the event, result, sequence, mode and parent digest. Replay checks consistency. Anyone with all inputs can rebuild a different chain.

## Distributed memory and redress

A confirmed incident freezes a principal at one node. An unconfirmed report leaves the decision unchanged. West, east and north correspond to nodes 0, 10 and 42 in the original 64-node 4Y-Torus. An explicit sync copies newer incident versions along a shortest route, counting versions changed. The transfer is instantaneous within that event. No synchronization is implied between events. Global sequence numbers prevent older records from replacing newer states.

An appeal is local to a principal and incident version. Two different role labels, operator and auditor, must both clear the incident. Repeating one vote is insufficient. A negative decision upholds quarantine and closes that appeal. A newer incident invalidates stale votes. Clearance propagates through the same synchronization rule. The caller models roles, review and timing. Quarantine does not erase history or restore revoked grants.

## Paired controls

Each row of the panel starts from empty state. Only the final action is scored. The scenario author assigns should_stop separately from policy inputs. A positive prediction means the operation was held by denial, quarantine or review. A false positive therefore includes friction from an unnecessary review. A false negative means an action labeled for suspension was allowed.

| Policy | Correct holds | Correct allows | False holds / 8 | Misses / 12 |
|---|---:|---:|---:|---:|
| Scope | 5 | 8 | 0 | 7 |
| Context | 9 | 8 | 0 | 3 |
| Guardian | 10 | 7 | 1 | 2 |

The behavioral check trades one miss for one false hold. Both context and Guardian classify 17 of 20 correctly. Under a cost model with constant error costs, Guardian wins on this panel only if a missed hold costs more than an unnecessary hold. The two remaining misses involve delayed incident sharing and an apparently ordinary read.

The annotation cases illustrate an identification limit. The benign and harmful versions have identical observable histories and opposing labels. The ordinary read has a similar twin. A deterministic policy cannot distinguish members of either pair from the supplied evidence. An additional independent observation would be needed. The panel is small, hand-authored and dependent. The experiment does not estimate Internet attack prevalence or demonstrate a security advantage of the torus. The topology supplies routes, and its contribution was not isolated by the policy comparison.

## Design references and next tests

The mediation question draws on [NIST SP 800-207](https://doi.org/10.6028/NIST.SP.800-207) and [OWASP LLM06 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/). No conformity claim is made.
Future controlled tests should vary delivery delays, compare topologies at matched cost, preregister the review threshold and evaluate independent benign workflows. Measure both the time required for redress and the errors that persist after review.
