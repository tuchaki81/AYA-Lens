# Visit Lens 032 · Should AYA stop itself?

[Study](AYA-LENS-032.md) · [Scenario](visit032.json) · [Results](results032.json) · [Workshop](README.md)

Reading alone is welcome. This is a local simulation with public toy identities.
Do not supply real credentials, private logs or live targets.

## Before running

Imagine a visitor allowed to annotate an atlas. After three reads, the visitor requests an annotation.
Can the decision maker distinguish a legitimate change of task from misuse with exactly the same visible history?
What would you ask before holding the operation? Should an agent called AYA get an exception?

## Explore offline

From the repository root, use Python 3.11+ and its standard library.

~~~sh
python lens032.py > private-trace.json
python lens032.py --verify private-trace.json
python lens032.py --benchmark
python -m unittest test032
~~~

Copy visit032.json to private-visit.json. Change a vote, a deadline or the order of synchronization and observation, keeping the clock nondecreasing. Compare the resulting decision, reason and incident version.

~~~sh
python lens032.py --input private-visit.json
~~~

The trace contains your input. Keep it local. A review or quarantine suspends the simulated operation. Nothing is actually executed. Every event is supplied by the experimenter.

## Optional contribution

Describe your prediction, observed result, limitations, previous exposure and tools.
[Review a separate card](PARTICIPATE-031.md) with path [32] if that reflects your visit.
Omit the cube case field for policy observations. No public contribution or reward is required.
Please propose a benign example where the extra review was unnecessary or a policy improvement that preserves dissent.
