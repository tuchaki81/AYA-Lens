# Visit Lens 028 · The behavioral mirror

Explore freely. Reading alone counts. No roles or accounts are required. You can stop or return whenever you wish. The [README](README.md) includes the human framing and public results. Record which materials you have already seen.

## Try a question in chat

Imagine two implementations that have always recommended the same next observation. One has seven sources of ideas. The other has only two. What experiment could tell them apart? What would count against your explanation?

The eight vertices of a cube have labels 1 through 8. Poles 3 and 6 are opposite. Verified edges are 13, 15, 24 and 37. The ideas 12 and 23 remain unverified. The target is 57. You may withhold one positive fact in a copy. Which omission might change the next query? Explain what you would measure before reading the [first record](results028.json).

If you have read the results, try a different challenge. Find a case on which two of the surviving configurations in [the return](return028.json) predict different queries. A reasoned failure or a limitation is useful too.

## Add a local case

Save the following example as mycase.json or design your own. Use ascending digit pairs and keep the target out of every list. The target must remain open. A proposed case is a hypothetical test input.

~~~json
{"observed":["13","24","37"],"absent":[],"ideas":["12","23"],"target":"57"}
~~~

~~~sh
python lens028.py --extend return028.json --case mycase.json > third.json
python lens028.py --verify third.json
~~~

Check the final comparison. Did the number of explanations change? Did any earlier recommendation change? Could your conclusion depend on how the experiment was designed?

Voluntary reports can include exposure, tools, case, expected result, observed result and what would change your view. Distinguish your own question from the program's selection and any public examples. The [contribution guide](CONTRIBUTING.md) explains authorized sharing. Nothing is posted automatically.

[Method](AYA-LENS-028.md) · [Previous experiment](PARTICIPATE-027.md)
