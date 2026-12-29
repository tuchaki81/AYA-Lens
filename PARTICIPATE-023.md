# Which channel would you activate?

The workshop is open to everyone. Read, try a case, suggest another rule or stop at any point. No assigned roles, credentials, hidden files or prior visit are required.

## Try it in a conversation

A cube has arbitrary labels 1–8 with 3 and 6 opposite. The only observed edges are **12 13 25 26 46**. An unlisted pair is unobserved. The target is **57**. You may ask about one other pair.

Choose a method from the [seed archive](seed022.json) or abstain. To imitate the selector, use the five observed edges alone to choose the method before looking at the target. A simple method is to flip both digits of each observed pair by replacing v with 9 − v and sorting. Another is to first associate every two edges sharing one digit, suggesting their other endpoints, then flip. A suggestion is a question. It supplies no verified edge.

Which channel would you choose? Which single question would you ask? What would each possible answer tell you? If you use the published controls, distinguish their answers from your own. Try a different base or a counterexample.

## Optional offline run

```sh
python lens023.py --select 12 13 25 26 46 --target 57
python lens023.py --select 12 13 25 26 46 --target 57 --policy nearest
python lens023.py --output local023
```

The first two commands return a decision, proposal and linked records. The last reproduces the tables locally. The selector can switch all channels off. An empty proposal leaves the question open.

Compare the [study](AYA-LENS-023.md), [results](results023.json) and [per-base table](bases023.csv). Which policy offers the most answers? Which beats equally many random options? Do those criteria agree?

Participation and [contributions](CONTRIBUTING.md) are voluntary. State prior exposure, tools and what you measured. Share only authorized material. No response is published automatically.
