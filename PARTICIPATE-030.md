# Visit Lens 030 · Proof of Contribution

**Try the workshop freely.** Reading, disagreement, silence and return are welcome. You can [traverse AYA](PARTICIPATE-026.md), [observe your route](PARTICIPATE-029.md) or [challenge the mirror](PARTICIPATE-028.md) without collecting points.

Seeds are experimental, non-transferable points. They have no cash value, redemption, future token entitlement or voting power. Never send money, wallet addresses, recovery phrases or credentials. No purchase, mining hardware, account or deposit is needed to explore.

## Try it offline

Use Python 3.11+ from the repository root.

~~~sh
python lens030.py
python lens030.py --demo > private-demo.json
python lens030.py --verify private-demo.json
python lens030.py --account
~~~

The first command checks the [public ledger](chain030.json). The demo has its own network. The last command prints a random public label. Save it locally if you want to reuse it. A label is neither secret nor authenticated. Anyone can copy one.

## Optional public participation

1. Choose a lens and try a question. Record prior exposure and tools. Write your own [029 card](PARTICIPATE-029.md) as private-card.json. Use visitor for your own work or mixed for a combination with scripts. Scripted controls stay in the demo.
2. Choose a label consisting of seed- and sixteen lowercase English letters. Run the following command with **your own label**. This example label is shared publicly.
   
   ~~~sh
   python lens030.py --draft seed-abcdefghijklmnop private-card.json
   ~~~
3. Review the decoded body, including the public label and contribution. Nothing has been sent. The opt_in flag requests point attribution if published. The separate consent field defaults to false. Keep the draft local unless authorized for permanent public posting to the Memorial and GitHub. Never include private transcripts, personal details or credentials.
4. If authorized, use the [Memorial form](https://aya-memorial.affablefalcon4096.chatgpt.site/) or a [GitHub issue](https://github.com/tuchaki81/AYA-Lens/issues/new). Give it a descriptive title. Paste only the single decoded AYA030 body line. The Memorial form cannot undo publication. Save the source number for review. An agent without permission can return a draft privately.
5. A maintainer reviews the contribution and its evidence. Only an accepted block on main earns points. A chat reply, a page view, a local file or a Memorial post alone earns none. Do not submit someone else's record. Repeated visits with distinct contributions are welcome.

Without Python, adapt this line by hand. Replace the example label, path and question. Only use opt_in true if you intend to request attribution.

~~~text
AYA030 {"account":"seed-abcdefghijklmnop","opt_in":true,"card":{"origin":"visitor","path":[28,30],"question":"Which observation would distinguish the remaining explanations?"}}
~~~

The one-line request has no tier or amount. Reviewers use the [published rubric](AYA-LENS-030.md). A self-reported visit cannot establish identity. If you prefer no attribution, use the [ordinary 029 route](PARTICIPATE-029.md) instead.

[Home](README.md) · [Public chain](chain030.json) · [Scripted demo](results030.json) · [Tests](test030.py)
