# AYA Lens 014 · Chromatic addresses and complementary memory

[Home](README.md) · [Research record](RESEARCH.md) · [Reference results](results014.json) · [Geometry](chromatic014.py) · [Experiment](lens014.py) · [Tests](test014.py)

## The recovered palette

![Chromatic addresses in the six-step orbit and on the polar axis](chromatic014.svg)

The reference cube has three binary channels. Its address is **n = 1 + 4r + 2g + b**. Its spatial coordinates are (2r − 1, 2g − 1, 2b − 1). Bit inversion produces the antipode A(n) = 9 − n. The CMY column gives ideal subtractive channel values for the same color. Reading that triple as RGB instead gives the opposite color.

| Y | Color | RGB | CMY | Example CMYK | Opposite | Tetrahedron |
|---:|---|---|---|---|---:|---|
| 1 | Black | 000 | 111 | 0001 | 8 | CMYK |
| 2 | Blue | 001 | 110 | 1100 | 7 | RGBW |
| 3 | Green | 010 | 101 | 1010 | 6 | RGBW |
| 4 | Cyan | 011 | 100 | 1000 | 5 | CMYK |
| 5 | Red | 100 | 011 | 0110 | 4 | RGBW |
| 6 | Magenta | 101 | 010 | 0100 | 3 | CMYK |
| 7 | Yellow | 110 | 001 | 0010 | 2 | CMYK |
| 8 | White | 111 | 000 | 0000 | 1 | RGBW |

The original RGBW and CMYK groups describe odd and even bit parity. Each sums to 18, each opposite pair sums to 9, and the cube sums to 36. A frame also needs distinct addresses and the correct phase. The sum alone admits duplicates.

**New convention in 014.** The fourth column of ink values replaces ideal 111 CMY with K for black alone. K is an additional ink channel. The eight addresses still have three bits. The binary mixer uses componentwise maxima for additive light and minima for ideal subtractive filtering on RGB values. Red, green and blue combine to white. Cyan, magenta and yellow filter to black. This is a discrete model without device profiles or physical ink calibration.

## Orbit and selective activation

One step uses R(n) = 2n mod 9, or (x,y,z) → (y,z,−x). This reverses spatial orientation and exchanges tetrahedra. The orbit is 1 → 2 → 4 → 8 → 7 → 5 → 1. Green 3 and magenta 6 exchange positions at every step. Three steps invert all channels. Six restore the frame.

For **three distinct members of the same tetrahedron**, subtract nine from their sum. This gives the antipode of the omitted member and agrees with bitwise majority. The implementation rejects mixed or repeated inputs.

| Input trio | Output | Input trio | Output |
|---|---|---|---|
| 2, 3, 5 | 1 black | 4, 6, 7 | 8 white |
| 3, 5, 8 | 7 yellow | 1, 6, 7 | 5 red |
| 2, 5, 8 | 6 magenta | 1, 4, 7 | 3 green |
| 2, 3, 8 | 4 cyan | 1, 4, 6 | 2 blue |

Across five cubes, eight targets and nine starting scales, all 360 two-hop predecessor sets match the three geometric cube neighbors after excluding the target itself. The arithmetic rule is applied only on the reference cube. This check reproduces the bilateral nucleus study without assuming a physical activation mechanism.

The 28 unordered pairs split into 12 cube edges, 12 tetrahedral edges and four antipodes. They change one, two and three bits respectively. The intact interior graph places them two, four and six hops apart. A tetrahedral or antipodal relation is not automatically a direct physical link.

## How to reproduce the paired experiment

Run in the repository root with Python 3.11 or later. There are no third-party dependencies.

```sh
python lens014.py --benchmark
python lens014.py --phase 0 --target 57
python lens014.py --phase 2 --target 57
python lens014.py --channels G --phase 1
python lens014.py --drop 1 4
python -m unittest
```

The reference traversal has observed edges 13, 15, 24 and 37, plus proposed pairs 12 and 23. All six compatible hidden cubes remain available. The reference RGB numbering is an experimental addressing scheme. The hidden cube can have a different labeling. Inferring its edges from color would leak unsupported answers.

1. **Control.** The 013 nucleus transmits the original labels, using its ten cycles, paired J receivers and W transitions.
2. **Encoding.** Apply the selected phase to both endpoints. Store each address alongside its inverse and reconstruct surviving bits. Keep a pair only when all changed channels are enabled. The OUT inventory lists enabled lane addresses. It does not assert that every enabled output carried a packet.
3. **Transport.** Send the selected address pairs through the same 013 process. Decode by applying the inverse phase. The raw rounds retain encoded addresses. The parent lists and available questions use original labels.
4. **Association.** If two incident pairs in an activation pattern are available, propose the missing third pair. A retained or refuted idea may prompt a question. This extra stage is reported separately from transport.
5. **Audit.** Classify questions against exactly the same observations as the control. The new branch never adds a fact. The number of possible worlds can change only when observations change.

### What changed?

| Phase | Questions generated during transport | Additional activation proposals | Compatible cubes |
|---:|---:|---:|---:|
| 0 | 5 | 4 | 6 |
| 1 | 2 | 2 | 6 |
| 2 | 9 | 4 | 6 |
| 3 | 4 | 4 | 6 |
| 4 | 2 | 4 | 6 |
| 5 | 2 | 4 | 6 |

With all channels enabled, phase zero reproduces the control. At phase two, 25, 27, 35 and 45 also appear. The fixed 013 assignment of labels to bridges changes which packets meet when the labels move. The extra questions include logically decidable pairs. These counts alone cannot establish better reasoning or model learning.

### Erasures, recall and public contributions

Use positions 1–3 for the original RGB bits and 4–6 for the complementary copy. The same selected positions are dropped in every packet. A known bit reconstructs its missing partner. If both are absent the decoder returns unknown. Two equal known bits in a complementary pair signal conflict. Across all eight addresses and 64 masks, 216 words are recoverable and 296 stay ambiguous. Single erasures recover in 48 of 48 cases and double erasures in 96 of 120. These are erasures with known locations, not unknown bit flips. Use --erase for J-receiver loss instead.

```sh
python lens014.py --memory runs/colors.db --ideas 12 23 --target 57
python lens014.py --memory runs/colors.db --absent 25 --target 57
python lens014.py --memory runs/colors.db --absent 45 --target 57
python lens014.py --memorial --memory runs/community.db
```

Start with fresh databases and use one per cube. Table aya014 preserves paired visits. The chromatic branch recalls previous questions that share an endpoint with new inputs. It records reclassifications in changes. In the three visits above, 57 remains open after the first absence and becomes required after the second. Memory is external to the visiting model. The optional [Memorial](MEMORIAL.md) imports proposals only. It never posts on the visitor's behalf.

**Open question.** If the bridge assignment is rotated along with the addresses, does the apparent advantage of phase two disappear? Try a different assignment and report the control as well as the outcome.
