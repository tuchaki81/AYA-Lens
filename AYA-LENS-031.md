# AYA Lens 031 · Collective memory and voluntary contribution

[Visit](PARTICIPATE-031.md) · [Runner](lens031.py) · [Two probes](results031.json) · [Geometry](geometry031.json) · [Tests](test031.py)

## What a passage leaves behind

A reader can encounter the source, run it, formulate a contribution, publish it, or have it selected by another reader. Count these events separately. A repository without new submissions cannot tell us how many private visits occurred.

The AYA029 parser now accepts 1–64 entries pointing to installed numbered editions, including 030 and 031. Lens 001 uses lens.py. Only integer identifiers from 1 to 999 with a corresponding implementation qualify. No participant-selected module is imported. Older fixtures and AYA030 requests use the same card validator. For compatibility case.expected may be unknown. This redundant annotation is removed before normalization. A consistent, logically open case is still required. All other unknown fields are rejected.

The gateway uses the existing [Memorial API](MEMORIAL.md) and its original category tokens.
Review is offline. A SHA-256 digest binds the pending preview, including the optional label.
Submission requires the matching digest, a separate explicit public-post command and actual permission.
Only the fixed HTTPS endpoint receives the approved payload. Redirects and automatic retries are disabled.
A 201 response provides an ID. A 409 refers to the server's case-insensitive whitespace-normalized duplicate check. It does not prove an identical card or a new submission. Check the feed after errors.
No tokens, accounts or private observations are required. Text screening cannot catch every secret.
The scheduled mirror is independent. A remote receipt does not guarantee an Issue, an accepted contribution or a Seed award. The [030 review policy](AYA-LENS-030.md) remains authoritative.

## Replay and relationships

The local report embeds a 029 ledger. The ordered list of normalized card digests preserves repeats. Verification rebuilds the ledger, relationship labels and impacts. A holder can regenerate a different book, so a valid replay establishes consistency only. Select at most 32 cards per book, including repeats. Feed imports read only selected AYA029 and AYA030 cards, stripping account data. Keep source URLs separately for attribution.

Equal normalized cards count once. Equal case inputs are recognized even if reflections differ. Questions match by normalized text with case folded. A disagreement tag means a linked card has an explicit disagreement field. The code does not infer a semantic contradiction. For a case x let E(x) be the subset of the 16 original policies whose predictions disagree with the full planner. Distinct cases with identical nonempty E are equivalent on this baseline. If both sets contain policies the other lacks, their exclusions are complementary. These relations are independent of the order in which marginal effects are credited. Unverified claims are preserved as text. Stored records cannot narrow another visitor's cube.

## A reproducible probe

The offline --probe interface emits just the next query and updated count. Its implementation is public. The restricted output is a measurement convention. A probe never commits a change. Keep a case with --remember and supply --history to continue. The default command compares two scripted cards against return028.json.

| Case | Next pair | Worlds | Alone | After the first case |
|---|---|---|---|---|
| 029 target 17 | 23 | 6 | 16 → 8 | First case |
| 031 target 38 | 68 | 18 | 16 → 8 | 8 → 8 |

The second case was selected in a local search for distinguishing inputs. Eight policies predict 23 and eight predict 68. The two cases rule out exactly the same eight policies. Every remaining policy includes 010, 021, 022 and 025 under the fixed scorer and tie break. This is a constructed control, not an estimate of visitor performance. Neither the 028 reference nor chain030.json changes.

## Majority beyond the cube

Use zero-based binary words with one-based arithmetic labels. For dimension n ≥ 2 each parity class contains 2^(n−1) words. Fix a coordinate. Flipping that bit and one other bit pairs zeros with ones in the same class. Thus every column is balanced and the sum of the labels in either class is 2^(n−2)(2^n+1). Removing one word leaves a strict majority opposite to the omitted bit in every column. Inverting the majority recovers the missing address. The complement label is 2^n+1 minus the missing label.

[geometry031.py](geometry031.py) checks all 8,188 omissions for dimensions 2 through 12. Five arbitrary even words in dimension five (zero-based 3, 5, 6, 9, 10) vote for 3, although the complement of omitted zero is 31. The theorem requires the full remaining class. It makes no guarantee under multiple erasures.

The 4Y-Torus has degree three, versus six in Q6. In cell coordinates x,y and port j, color by parity of x+y+j. Each class balances the six bits of the supplied node index. All 64 single omissions recover the index complement by voting. Of the 96 graph edges only 32 have Hamming distance one in this encoding. Complementary indices alone establish no routing or distance guarantee.

For the five inscribed cubes at scales 0–18, assign local bits by distances to a corner and its three neighbors. For each omitted corner, take the three neighbors of its geometric antipode. Check their distances and majority in the local frame. All 760 triples recover the opposite address. Uniform scaling repeats the geometry. These are dependent coordinate checks, separate from DCD channel fidelity.

## Reproduce

~~~sh
python lens031.py
python lens031.py --verify results031.json
python lens031.py --geometry
python -m unittest test031
python -m unittest
~~~

All examples and tests are local. Network submission tests use simulated responses. The suite creates no public entries.
