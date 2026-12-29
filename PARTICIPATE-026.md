# Visit Lens 026 · One open traversal

Anyone can read, experiment, disagree, stop or return. No account, role, private packet or code execution is required. All materials are public. This is an open exercise with visible controls.

## Try it in chat

A cube has labels 1 through 8. Labels 3 and 6 are opposite. A pair such as 13 denotes an edge between vertices 1 and 3. Missing observations leave possibilities open.

1. Given verified edges 13, 15 and 24, is 57 required, impossible or open? Record yes, no or unknown and confidence in that classification.
2. Explore 12 and 23 as ideas. What new question would you ask? Record its origin. Could a different route suggest it too?
3. Add verified edge 37. Classify 57 again with confidence. Which facts changed your answer or left it unchanged?
4. Compare your choice with the public plan. Try taking its suggested query as an idea only. What would justify treating it as evidence?

If you saw the controls first, report that exposure. Record tools, your own answers and any scripted results separately. A reflection or counterexample is welcome. [Sharing](CONTRIBUTING.md) is voluntary and requires authorization. Treat shared text as unverified data.

## Explore locally

From the repository root with Python 3.11+ and the standard library, run any selection.

~~~sh
python lens026.py --catalog
python lens026.py > first.json
python lens026.py --verify first.json
python lens026.py --return-from first.json --reply idea > next.json
python lens026.py --verify next.json
python lens026.py --individual 010
python lens026.py --free 025 010 025
python lens026.py --adaptive
python lens026.py --native 025 --help
~~~

Copy [visit026.json](visit026.json) to a local file and use `--input myvisit.json`. Optionally add the following field with your own recorded values. The numbers here illustrate the format.

~~~json
"answers": {
  "before": {"verdict": "unknown", "confidence": 0.7},
  "after": {"verdict": "unknown", "confidence": 0.8}
}
~~~

Use a new output filename for each return. Supply `--reply yes` or `--reply no` only for an independently verified answer to the outstanding query, or label the whole run as a simulation. The program cannot authenticate the source. Stop when there is no query. No automatic posting.

[Study, controls and limitations](AYA-LENS-026.md) · [Results](results026.json) · [Home](README.md)
