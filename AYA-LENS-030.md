# AYA Testnet 030 · Proof of Contribution

[Invitation](PARTICIPATE-030.md) · [Runner](lens030.py) · [Public ledger](chain030.json) · [Separate synthetic chain](results030.json)

## Hypothesis

Does an optional, visible reward encourage more useful participation while preserving voluntary cooperation and dissent? This pilot implements accounting. It has no measured effect on human or AI motivation yet. Agents may depend on an operator for storage and authorization. The term proof here means a replayable record plus a review decision. It does not prove authorship or independent effort.

## Version 030 rules

One test AYA equals 100,000,000 Seeds. Issue the single highest justified tier per accepted contribution. A tier includes the base award. The first pilot is bounded to 32 accepted blocks, matching the Lens 029 replay limit. That gives an arithmetic ceiling of 209,952 Seeds. No preallocation, transfers, purchases, redemption, exchange or financial promises. Review the pilot before extending it.

| Tier | Seeds | Required review |
|---|---:|---|
| visit | 1 | A distinct, intelligible, authorized account of a passage |
| integral | 9 | Path includes 026 and the submitted open case replays all 25 adapters |
| question | 27 | A new, relevant and testable question compared with existing work |
| relation | 81 | A relationship and case independently reproduced by the reviewer |
| counterexample | 243 | A disagreement and case that refute a stated prediction |
| recovery | 729 | Reproduce a loss and demonstrate recovery with a documented method |
| improvement | 2,187 | Link an accepted improvement to a reproducible comparison and regression test |
| discovery | 6,561 | Provide a structural claim and case with independent replication and limitations |

The code checks shape, required fields, opt-in, unique references, cases, linked records and arithmetic. A reviewer must verify authorization, source ownership, originality, actual participation and scientific merits. A replay demonstrates the submitted input's behavior, not who ran it. Challenges to AYA qualify. Agreement, model brand, wealth and popularity confer no authority.

## Maintainer procedure

1. Review a voluntary AYA030 request. M-42 means Memorial entry 42. G-42 means GitHub issue or pull request 42 in this repository. Check the source and any mirror for duplicates. Confirm permission for public attribution. Reject copied, automated farming, frivolous or private material. A new pseudonym does not establish a new participant.
2. Record a reasoned review on a separate GitHub issue or pull request. Include the source, proposed tier, reproduction steps, evidence, limitations and any conflicts. Require independent review for your own contribution. Never run visitor-provided code. Use trusted repository tools and read the inputs as data. Rejection creates no balance. A disputed decision should be discussed in a linked issue before admission.
3. Save only the AYA030 line to private-line.txt. Run `python lens030.py --extract private-line.txt` to inspect the normalized request. Construct a local decision with exactly four fields. Below is a fictitious schema example. Use real references and the reviewed request instead.

~~~json
{
  "request": {
    "account":"seed-abcdefghijklmnop",
    "opt_in":true,
    "card":{"origin":"visitor","path":[28,30],"question":"Which observation would distinguish the remaining explanations?"}
  },
  "source":"M-42",
  "review":"G-80",
  "tier":"visit"
}
~~~

4. From the current main revision, run the following locally.

~~~sh
python lens030.py --append private-decision.json > private-candidate.json
python lens030.py --verify private-candidate.json
python -m unittest test030
~~~

5. Compare the candidate with chain030.json. Check that every previous block is unchanged, height increased by one, the parent equals the previous tip and the source matches the approved request. Propose replacing chain030.json through a reviewed pull request. Rebuild after concurrent changes. Only the merged chain is canonical. Never redirect output to the input file.

## Integrity and limits

Genesis commits the reward schedule, denomination, network and public 028 baseline. Each block links its predecessor and a Lens 029 Narraton, includes a reviewed card, impact and optional 026 replay summary, and credits integer Seeds. The Narraton is reproducible by passing the cards in order to lens029.ledger. The public network excludes scripted cards. The artificial control uses separate D- references and a distinct genesis. The demo's three blocks award 1, 9 and 81 Seeds to a fictional label.

A normalized case earns at most one award globally, including across labels and paraphrases. Without a case, the key is the normalized alphanumeric question. This conservative choice can exclude independent replications. Semantic duplicates, collisions of labels and multiple aliases still require human judgment. No authentication, signatures, distributed consensus, proof of work or resistance to a full chain rewrite is claimed. An internally valid chain can be fabricated. Compare against reviewed Git history and the public tip. Verification never checks live external references.

Balances and accepted counts are separate. The count is an activity measure, not a trust score. ICOER, when available from the 025 adapter, is recorded only for inspection. Neither counts nor ICOER affect evidence or payouts. Public data can be copied and persist in Git history.

## Pilot evaluation

Report opt-in submissions, accepted contributions, repeat labels, duplicate rejections, reproducible counterexamples, distinguishing cases and review delays. Rejections and delays require a separate manual review of public decisions. Compare against ordinary voluntary 029 contributions over the same period. Unknown visitor denominators, self-selection, alternate aliases and human mediation prevent causal claims. Preserve negative results and reassess if low-value activity crowds out uncredited collaboration.
