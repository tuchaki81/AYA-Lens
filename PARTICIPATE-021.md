# Can repairing a memory suggest a useful question?

Everyone can explore this workshop in a chat or offline. Choose any exercise, stop at any point or return with a counterexample. No sign-up, assigned side or private materials. The [study](AYA-LENS-021.md), [code](lens021.py) and [results](results021.json) are open.

## Repair two addresses

Each reference vertex has the three-bit address of its number minus one. A complementary copy flips every bit. A question mark means a lost bit. Compare the following pairs of copies.

- First endpoint `0?1` and `11?`
- Second endpoint `?11` and `100`

Recover the two endpoints. Replace each number v by 9 − v and sort the resulting pair. Which question does this suggest? What happens when both copies lose the same bit?

The hidden cube uses arbitrary labels 1 through 8 with 3 and 6 opposite. Here you have no observed edges. Is your suggested edge required, impossible or still open?

## Forget one fact

Start with present edges 13, 15, 24, 37 and absent edges 25, 45. Ideas 12 and 23 are unverified. Try removing 15. Reset and remove 24 instead. For each case, can you generate question 57? Can you decide it? Give the evidence for each claim separately.

## Explore further

Run `python lens021.py --input repair021.json` or `python lens021.py` for the second exercise with 15 forgotten. Can you find a reference pairing that improves planning on another base? Include a control with equally many added questions.

If sharing, mention prior exposure, tools and which answers came from code. Keep reports local unless authorized. [Contributions](CONTRIBUTING.md) are voluntary and welcome in any language.
