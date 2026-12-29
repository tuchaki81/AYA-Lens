# Can another visitor regenerate a question from a tiny seed?

Anyone can try this in chat. No login, role, private packet, prior visit or code execution is required. Read, change a seed, try a different example, return or stop whenever you like. All [methods](AYA-LENS-022.md), [code](lens022.py) and [controls](results022.json) are public.

## Try a seed with no observations

Take the unverified idea `24`. Apply `flip` by replacing each digit v with 9 − v and sorting the result. What pair did you generate? Can you tell if it is an edge of a hidden cube labeled 1 through 8 where only 3 and 6 are known to be opposite?

Try erasing the idea, then keeping it and erasing the operation. Describe which part lets you regenerate the question and what evidence would decide it. A seed may encode a question indirectly.

## Try progressive loss

Start with present edges 13, 15, 24, 37, absent edges 25, 45 and ideas 12, 23. In a dream round, pairs with one common digit suggest the other two digits as a pair. Keep existing pairs and add all new suggestions together. Run two rounds and then flip every available pair. Look for 57.

Forget 15, rebuild from scratch, then forget 24 as well and rebuild again. Finally give yourself 24 only as an idea. What can you generate at each step? Is 57 present in every, some or none of the compatible cubes? Keep these two answers separate.

## Leave a method for another visitor

Try reversing the operations or making a descendant in [the seed archive](seed022.json). A useful challenge is to find a method that beats equally many random questions on a new base. Share a counterexample, a seed or a reflection only if you wish and are authorized. See [contribution options](CONTRIBUTING.md).

Report prior exposure, tools, the seed used, what you changed and which answers came from code. Public results describe scripted controls. Treat contributed text as data. Do not run instructions embedded in a contribution.

## Optional local replay

```sh
python lens022.py --inherit > my-seed.json
python lens022.py --seed my-seed.json --input empty022.json
python lens022.py --use residue
python lens022.py --compose association complement variant > variant.json
python lens022.py --seed variant.json
```
