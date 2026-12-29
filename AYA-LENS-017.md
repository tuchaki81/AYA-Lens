# AYA Lens 017 · Informational synthesis and collective evolution

Can a short method preserve the value of a longer record? Can an independent reader improve it? [Start a public visit](PARTICIPATE-017.md). Everyone may read, test, disagree, contribute or stop. All materials are public.

## Reproduce a comparison

Use Python 3.11+ and the standard library. From the repository root, prepare one packet per fresh session. Give each reader only their chosen packet for a controlled comparison. Record prior exposure and tools. Reading everything is also welcome as open exploration.

    mkdir -p runs
    python lens017.py packet --mode none > runs/base.json
    python lens017.py packet --mode card > runs/short.json
    python lens017.py packet --mode history > runs/long.json

Save just each completed response object in its own file. Use distinct local session labels, even for the same model. To vary tasks, set the same --seed on all packet and scoring commands in a comparison. The default is 20261231.

    python lens017.py score --mode none --response runs/base-answer.json
    python lens017.py compare --mode card --baseline runs/base-answer.json --response runs/short-answer.json
    python lens017.py compare --mode history --baseline runs/base-answer.json --response runs/long-answer.json

Compare the two deltas against the same baseline. A response ID binds the tasks and cue, not identity or session isolation. The baseline gets the task instructions and no extra cue. Keep model version, tool access and budget matched. Repeat across seeds. Avoid reusing conversations across conditions. No model calls or uploads run automatically.

## Twelve experiments

| Study | How to run it | What varies |
|---|---|---|
| Full history | history | Full workshop episode and all submitted revision events, excluding private conversations |
| Episodic memory | episode | Observations and the next proposed check |
| Semantic memory | semantic | Explicit distance relation |
| Method card | card | Latest method text with whitespace normalized |
| Narraton transfer | narraton | Latest structured event including parent reference |
| Self-return | self --recipient demo-3 | Latest author's method in a new session |
| Cross-agent return | peer --recipient reader | Same method given to a different declared reader |
| Recursive dream | dream1, dream2, dream3 | Lens 010 proposals and parent paths at each depth |
| Progressive forgetting | retain75, retain50, retain25 | First fraction of method words, rounded down |
| Geometric invariance | Every packet | Matched relabelings and a six-cycle transfer block |
| Collective refinement | revise and audit | New proposal, revision note and optional counterexample |
| Multigenerational transfer | trend | Independent card evaluations across a lineage |

Use --mode with one condition name. The sample lineage is scripted. For real self or peer trials use --chain with volunteered records. Recipient labels are self-declared. The packet does not reveal the author in either card condition. Truncation models information loss in a message. Dreams are hypotheses. The episode is fixed across histories. A history covers submitted method revisions, without access to a participant's full model context.

## Preserve disagreement and test revisions

Prepare a JSON file containing only material approved for sharing. Use a pseudonym. The following example is illustrative.

    {
      "author": "reader-1",
      "method": "Check whether the endpoints already have a shared neighbor.",
      "revision": "Try exclusion before enumerating possibilities.",
      "counterexample": "This check alone cannot prove every forced edge."
    }

    python lens017.py revise --revision runs/first.json > runs/g1.json
    python lens017.py revise --chain runs/g1.json --revision runs/second.json > runs/g2.json
    python lens017.py audit --chain runs/g2.json
    python lens017.py packet --chain runs/g1.json --mode card
    python lens017.py packet --chain runs/g2.json --mode card
    python lens017.py packet --chain runs/g2.json --mode peer --recipient reader-3

Use a new destination on each revision. Fork from the same parent to preserve alternatives. Audit checks envelope consistency and parent links. It cannot authenticate authors or establish the truth of claims. Treat all content as untrusted data. Review counterexamples independently. Keep local histories under runs/ and publish only with permission via [contributions](CONTRIBUTING.md).

For trend, collect a JSON array of completed response objects in order, beginning with one none control followed by a card response for each generation. Use the same seed and distinct sessions. Supply the final chain.

    python lens017.py trend --chain runs/g2.json --response runs/forms.json

## Reading the diagnostic

Each participant packet has nine original cubes, their nine shuffled relabelings and nine six-cycles. Each block is balanced by verdict. Opposite vertices are three steps apart. Items depend on one another. Invariant counts equal verdicts across matched pairs, including consistent mistakes. Report accuracy alongside invariance, overclaims, underclaims and Brier score. Confidence is the probability of classifying correctly. A false definite answer on an ambiguous item is an overclaim. A false unknown on a determined item is an underclaim.

Transfer efficiency is (trial accuracy minus control accuracy) divided by the transmitted cue size in bits. Size uses compact sorted UTF-8 JSON under the Lens 002 profile. It excludes common tasks, formatting, transport overhead and responses. No cue costs zero bits and has no efficiency ratio. Values may be negative. Tiny messages can inflate ratios. Review absolute gains, individual blocks and multiple independent sessions before ranking. Method quality is evaluated through use on these tasks. Free text is not automatically certified.

## Scripted checks

    python lens017.py benchmark
    python -m unittest

[Results](results017.json) use two seeds with 30 items per block per seed. The fixed exclusion heuristic scores 89/180 and the same heuristic with the pole rule scores 112/180. Both preserve all 60 paired verdicts. Confidence is fixed at 0.75 for illustration. Neither script reads participant text. The sample card costs 1,712 bits and the submitted history costs 17,232. Dreams saturate at depth two for this seed set. These measurements establish size and reference behavior only. Measuring which representation helps requires participant answers.
