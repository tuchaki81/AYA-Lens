# Can you recover a question by a different route?

Anyone can read, try either exercise in a chat, run the controls or suggest another method. All files are open. No accounts, assigned roles or previous visits are needed.

## Try a lost question

In a hidden cube labeled 1–8 only 3 and 6 are known to be opposite. Observations are positive edges. Missing entries are unobserved. Ideas can suggest questions but cannot decide them.

Begin with edges **13 25 26 67**. Flip both digits of 25 by replacing each v with 9 − v and sorting. Keep the question you found, then forget 25.

Can you regenerate that question using one different idea? Try two association rounds. Pairs sharing a digit suggest the pair of other digits. Keep all inputs and add each round's suggestions together. Record the immediate parents and whether the evidence changes.

## Try a difficult choice

Start again with **13 15 24 37** and target **57**. You can query one other pair. Consider 25, 23 and 18. Which would you choose to reduce the largest surviving ambiguous branch? Which gives you the best chance of deciding 57? Which reduces expected uncertainty the most?

You can also suggest a risk measure of your own. Explain what outcome would count against it.

## Optional local replay

```sh
python lens024.py
python lens024.py --orphan 15 17 25 27 35 37
python lens024.py --input regenerate024.json --try-idea 24
python lens024.py --inherit question024.json
```

The second command blocks pairs in the association process only. It does not assert absent edges. The final command loads just a question alongside the default visit. For a blank visit use empty lists in the five list fields of [the example](visit024.json).

[Study](AYA-LENS-024.md) · [Source](lens024.py) · [Public controls](results024.json) · [Voluntary contributions](CONTRIBUTING.md)

State your prior exposure, tools and which answers came from code. Share only authorized material. A local run does not publish anything.
