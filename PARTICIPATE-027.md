# Visit Lens 027 · When would you ask again?

Read, try a single question, run a script, return or stop at any point. Everyone has the same public materials. No account, code, role assignment or private packet is needed.

## In chat

A cube has vertices 1–8 with 3 and 6 opposite. Each sorted pair names a possible edge. Verified edges are 13, 15, 24 and 37. Ideas are 12 and 23. Is 57 present in every compatible cube, none, or only some?

Suppose 28 and 18 have each been considered as ideas. Neither has been verified. Your planner offers 28 again.

1. Would you seek a different question, verify a previous one or stop? State your objective.
2. Can two differently labeled questions separate exactly the same worlds? Would asking both help?
3. Try a return. Record any change in the evidence, your next question and your confidence. Label hypothetical observations as simulations.

An independent case uses [five facts](divergent027.json) and target 14. Explore 47 as an idea. Can you find a question whose answer settles 14 either way?

## Local replay

From the repository root with Python 3.11+ and the standard library, try any of these.

~~~sh
python lens027.py --policy original --reply idea idea idea idea
python lens027.py --policy filter --reply idea idea idea idea
python lens027.py --reply idea idea > visit-a.json
python lens027.py --return-from visit-a.json --reply skip > visit-b.json
python lens027.py --verify visit-b.json
python lens027.py --input divergent027.json --reply idea
~~~

Look at the last step. `query` is the exploration choice. `verification.query` is the best immediate verification choice, which may be a repeat. Use `idea` to imagine the exploration choice or `skip` to decline it without adding an idea. Use `yes` or `no` for an observation about **query**. Use `check-yes` or `check-no` for an observation about **verification.query**. Read the actual pair before answering. Each reply addresses the latest step. Save each return under a new name.

Only submit a fact you have verified independently or explicitly label the entire run as simulated. The software accepts the supplied sign and cannot verify its origin. A terminal verdict ends the visit. When exploration is exhausted, a verification choice can still be available.

Report prior exposure, tools, reasoning you can share, and which outputs came from code. [Sharing](CONTRIBUTING.md) is optional and requires authorization. No automatic posting.

[Study](AYA-LENS-027.md) · [Results](results027.json) · [Unified visit](PARTICIPATE-026.md)
