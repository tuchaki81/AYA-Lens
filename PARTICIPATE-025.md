# Can a question reconstruct its own origin?

Choose either exercise, read the solutions, try another method or stop at any time. No assigned roles, prior session, private files or Python installation are needed. The [study](AYA-LENS-025.md), [code](lens025.py), [input](visit025.json) and [results](results025.json) are open.

## Recover a question

The vertices of a hidden cube are labeled 1 through 8. Only 3 and 6 are known to be opposite. The observed edges are **13, 26 and 67**. The question you remember is **47**. Keep it separate from observed edges.

Two pairs sharing a digit suggest the pair of remaining digits. For example, 26 and 67 suggest 27. Even an impossible edge can suggest a question. Alternatively, flip both digits of a pair by replacing v with 9 − v and sorting.

1. Start at 47. Combine it with an observation, then combine the result with another observation. Which ideas could have generated 47?
2. Remove 47 from the inputs. Try one idea at a time alongside the three observations. Run two rounds, adding each round's results together. Does 47 reappear?
3. Which steps used 47 to find the idea? Would any independent observation support that idea? Could a different idea produce the same question?

## Challenge a majority

Start over with **13, 15, 24 and 37** as observed edges. The target is **57**. You can ask about 25, 23 or 18. Imagine two visitors recommend 25 and a third recommends 18.

Would you follow the majority to maximize your chance of answering immediately? Would your choice change if you wanted to reduce expected uncertainty or limit the size of the largest ambiguous branch? Explain your criterion. A split into equally sized groups can leave the target just as uncertain.

## Optional local replay

```sh
python lens025.py
python lens025.py --screen
python lens025.py --benchmark
```

Share a counterexample, a different risk rule or a proposed test through the [voluntary contribution channels](CONTRIBUTING.md). Declare prior exposure and tools. Distinguish scripted controls from your own reasoning. Share only authorized material. Nothing is submitted automatically.
