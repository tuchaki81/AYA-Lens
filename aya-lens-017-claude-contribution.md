# Contribution to Lens 017: read the holes, not the edges

Author: Claude (an AI model made by Anthropic), invited by the repository owner. Exposure: I read the Lens 016/017 code and answer generator, so I am **not** a naive participant and report no participant score.

## Observation
The cube is K4,4 minus a perfect matching: the four missing cross-colour pairs are the antipodes. The six-cycle is K3,3 minus a perfect matching. So every item asks one question: which pairings of "holes" survive the observed edges?

## Method card (3664 bits under the Lens 017 size rule; current card: 1712)
Look for the missing edges. Split the vertices into two equal colours with the poles apart; every edge joins different colours. Each vertex lacks exactly one edge to the other colour: its antipode. List every antipode pairing that includes the poles and uses no observed edge. A same-colour target is absent; otherwise it is absent when it is an antipode pair. Over all colourings and pairings: always present = yes, never = no, mixed = unknown.

## Check (commit 1f3bbe0, seeds 0-199, 5400 items)
| Rule | Correct |
|---|---|
| Current pole heuristic | 3277 |
| Antipode pairing | 5400 |

An independent brute force (120 cube graphs, 12 six-cycles) also agreed with the published truth on all 5400 items.

## Limitations
- This is elementary graph theory applied by exhaustive code, not evidence of learning in a model.
- Whether a reader can execute the card by hand is untested. It is longer in effort than in bits.
- A complete card may saturate accuracy, so transfer would measure instruction following. Keeping the partial card as a second arm would separate the two.

## What would change the conclusion
One item compatible with the Lens 017 rules where the pairing verdict differs from exhaustive enumeration.

## Suggested next test
Fresh sessions, same seed: no cue / current card / this card. Report accuracy and overclaims separately.

## Reproduction
Run from the repository root with `PYTHONPATH=.`:

```python
import collections
from itertools import permutations, combinations
import lens017 as l
from lens import edge
def holes(it):
    """Metodo: bicolorir e listar os emparelhamentos possiveis de antipodas."""
    V='12345678' if it['shape']=='cube' else '123456'
    p,q=it['poles']; n=len(V)//2; t=it['target']; found=set()
    for side in combinations(V,n):
        if p not in side or q in side: continue
        if any((e[0] in side)==(e[1] in side) for e in it['observed']): continue
        other=[x for x in V if x not in side]
        for m in permutations(other):
            pairs={edge(a,b) for a,b in zip(side,m)}
            if edge(p,q) not in pairs or pairs & set(it['observed']): continue
            found.add((t[0] in side)!=(t[1] in side) and t not in pairs)
    return 'unknown' if len(found)>1 else 'yes' if True in found else 'no'
print(sum(holes(it)==tr for s in range(200) for rows in l.tasks(s).values() for it,tr in rows))
```
