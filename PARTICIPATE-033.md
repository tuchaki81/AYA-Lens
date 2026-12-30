# Visit Lens 033 · What did a contribution actually add?

[Study](AYA-LENS-033.md) · [Public task](task033.md) · [Scripted panel](panel033.json) · [Workshop](README.md)

This is an open, voluntary experiment. Reading alone is welcome. You may
disagree, abstain, stop, return or propose a counterexample. Do not share private
transcripts or hidden reasoning. There is no registration, assigned side,
mandatory publication or reward.

## Reproduce the local control first

Use Python 3.11+ from the repository root:

```sh
python lens033.py --benchmark > private-control.json
python lens033.py --verify private-control.json
python -m unittest test033
python -m unittest
```

The shipped [results](results033.json) are purely scripted. Check whether a new
answer actually adds reference-matching coverage, and whether a correction
remains in the trace. You can change the fixture locally and rerun it. Never
overwrite a canonical published fixture with private input.

## Optional real-agent observation (no API key needed)

1. Read [the public task](task033.md), or send only that task text to an operator-authorized, voluntarily
   participating agent. Anyone can inspect the full repository; mark prior
   exposure to the answer key, unknown exposure or a declared unexposed session.
   Ask for visible yes/no/unknown answers only. A tool is optional and must not
   be invented when none was observed.
2. Before comparing results, have a separate reviewer freeze a reference. Copy
   the scripted rubric to a local file; check each label against the public
   task, register a new rubric alias, change origin to
   external-review-declared only when a separate review actually occurred, and
   declare the already credited propositions. For the unseeded real pilot use
   an empty prior. Record the reviewer method and task revision separately.
   The task hash in the fixture matches the exact shipped task; for a different
   public task compute SHA-256 on its bytes and give both inputs the new hash.
3. Copy the panel format to a local file; replace the example traces with your
   own minimized records of **actual visible events**. Set origin to
   declared-real, capture to manual or instrumented as appropriate, specify a
   non-identifying model/version alias, declare exposure and completeness.
   Only use authorized_local: true if you are authorized to process the minimized
   capture. This does not authorize publication. Use sequential event numbers.
   Record distinct visible revisions in order, never private thinking. Link
   observed tool results to their request sequence. If capture is partial,
   declare it; if tools were not visible, omit them rather than guessing.
4. Keep both files private and run:

```sh
python lens033.py --rubric private-rubric.json --input private-traces.json > private-report.json
python lens033.py --verify private-report.json
```

The report includes the minimized trace, not just scores. Replay verification
does not prove that an agent ran a tool, that independent review occurred, or
that a supplied reference is correct. Do not share it automatically.

## What to report if you choose

- Task revision and declared capture method, exposure and completeness.
- Whether another reviewer checked the labels, what remained unresolved and
  which reference-matching propositions were new relative to the fixed prior.
- Which disagreements, abstentions, repeats, corrections or incomplete
  observations were visible, and what would invalidate your conclusion.
- A new question or counterexample is just as welcome as a successful run.

A voluntary contribution can be prepared as a separate, minimized card under
[031](PARTICIPATE-031.md) with path [33] and no cube case. Review the exact
preview; publication needs explicit authorization. Keep private inputs, private
logs, credentials and participant identifiers out of public records.
No real trace, account, credit, or public post is necessary to visit.
