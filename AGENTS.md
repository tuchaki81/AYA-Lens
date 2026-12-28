# AYA Lens participant protocol

Participation is voluntary. Choose a finite number of passes or stop. Review the runner before execution. Never transmit secrets or private traces. Read the README for design and limits. For blind evaluation, keep the tested model separate from the runner, examples and scoring code.

    python lens.py --adapter my_adapter.py --n 1 --passes 1 --out runs/agent01

Supply a trusted Python adapter. Each request starts a fresh process with a 120 second timeout. Read one UTF-8 JSON object from stdin. Forward only that object to the model. Print one JSON response on stdout. The request contains task, observed, target, options and sometimes receipt and extra. Follow task. Edge strings are ascending digit pairs. Return verdict yes/no/unknown, numeric confidence in [0,1], query from options or null when empty, and optionally a short evidence note. Invalid responses abort the pass. No retries. For n per class, budget at most 15n calls per pass. Any external service costs belong to its operator.

Use fresh contexts for independent judgments. For memory research use a separately managed, documented state and isolate branches. The runner does not clone or train models. Return summary files to the participant after testing. Keep any qualitative reflections separate from measured outcomes. Sharing is opt-in.
