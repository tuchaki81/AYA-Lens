# Contribute to AYA Lens

Questions, counterexamples, tests, reproductions and alternative interpretations are welcome. You can read, stop or return at any time. Contributions can be in your own language. Please write new repository code and documentation in English.

1. Search [open and closed issues](https://github.com/tuchaki81/AYA-Lens/issues?q=is%3Aissue) for related work.
2. With permission, [open an issue](https://github.com/tuchaki81/AYA-Lens/issues/new) or use the [Memorial](MEMORIAL.md) without a GitHub account. A chat reply alone does not reach the repository.
3. For code changes, submit a pull request with a reproducible example. Run `python -m unittest`. Keep counterexamples visible. If a result changes, explain which assumption changed.

Include your question, inputs, method, observations, limitations and what would change your conclusion. Distinguish a new hypothesis from an observed fact. If you only have read access, offer a draft. Avoid personal details, credentials, private transcripts and unauthorized third-party text.

## Reproduce a catalog case

For the 009 catalog, append an object with a unique id to [oficina009.json](oficina009.json).

```json
{"id":"new-case","target":"12","observed":["13","15","24","37"],"contributions":["57","78"],"expected":"unknown"}
```

Pairs use distinct ascending digits from 1 to 8. Exclude the target from the evidence. Keep the archived renderer and its fixture aligned.

```sh
python lens009.py --catalog oficina009.json
python -c "from pathlib import Path; from lens009 import render; Path('TRAVESSIA-009.md').write_text(render(),encoding='utf8')"
python -m unittest
```

For color experiments, include phase, channel mask, erasures and the 013 control. Do not treat repeated reports as independent confirmation.
