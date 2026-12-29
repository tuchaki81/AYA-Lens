# Research record · Chromatic studies

[Current experiment](AYA-LENS-014.md) · [Reproduced values](results014.json) · [Tests](test014.py)

## Provenance and scope

This English reconstruction connects the recoverable chromatic definitions, geometry, route counts and controls from the December 2026 AYA studies. It distinguishes source data, recomputed properties, earlier simulations and new experiments. The original documents used Portuguese and several indexing conventions.

### DCD-001 and AYA V2.0 DCD

The original Dual Chromatic Dodecahedral Architecture package dated December 17 was recovered from the DCD preprint v1.1 supplement, under sources/AYA_DCD_001.zip. The following data files preserve the original contents.

- [Architecture](dcd001-architecture.json) contains states, five cubes, faces, ports, connectors and example arcs.
- [Parity](dcd001-parity.csv) records the 64 state and inversion combinations. With known expected parity, odd flips are detected and even flips escape. Parity alone cannot correct a word.
- [Face failures](dcd001-face-failures.csv) covers all 4,096 subsets of the twelve bidirectional face links. All one- and two-face losses leave the reference cube connected. Of 220 three-face losses, 212 remain connected.
- [Routing](dcd001-routing.csv) compares the face graph, disconnected tetrahedra, hypothetical extra links and the shared five-cube graph. Extra direct links require resources or multiplexing.

The December 18 audit and the consolidated DCD geometry define 8 Y × 3 face incidences × 2 directions × 3 terminals. There are 48 ports and 144 terminals, split equally between IN and OUT. A tetrahedron accounts for 24 ports and 72 terminals. A pentagonal face has two Y, four ports and twelve terminals. The example connects each output to the matching input on the other Y of that face. Its 72 directed connections consume all 144 terminals internally. Five independent copies would have 40 Y occurrences in 20 geometric locations, 240 ports and 720 terminals. These are logical resources. They do not count qubits or demonstrate an optical device.

The original lane numbers had no physical color assignment. Edition 014 uses lane 1 for R, 2 for G and 3 for B as an explicit software convention. The archived JSON retains the original numeric lanes. The face axis indicates the changing bit on a cube edge, independently of those lane labels.

### Address crosswalk

DCD F numbers and later W numbers differ. Match by the two reference vertices and verify the complete pentagon by its spatial coordinates. The full old-index-to-V translation and all twelve matches appear under crosswalk in the results.

| Original F | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Cell W | 1 | 2 | 3 | 8 | 6 | 4 | 9 | 12 | 7 | 5 | 11 | 10 |
| RGB edge | 12 | 13 | 15 | 24 | 26 | 34 | 37 | 48 | 56 | 57 | 68 | 78 |

### AI–008 · The cube, poles and inner scales

The December 21 report and route package separate the nonpolar circuit W1 → W8 → W12 → W10 → W5 → W3 from the polar circuit W2 → W6 → W4 → W11 → W9 → W7. Each face contains exactly two reference vertices. The three-hop descent W → J → V → W advances two scales. There are 30 such passages per origin, ten retaining direction and four toward each of five neighbors. Applying one R per link or one R per scale does not explain every shortest descent.

From each W at scale zero to its antipode at scale six, breadth-first search gives 640 nine-hop paths. Ten face sequences have 64 variants each. No polar origin stays entirely polar. Nonpolar origins have 128 paths in their family. Exactly 32 paths use RGB vertices for all three V visits. Four color sequences have eight variants each. Two different channels change, one per transition. The axis of the starting edge stays fixed. For example, W1 → W8 → W12 → W10 visits blue, cyan and white.

### AI–009 and AI–010 · Orientation and two preserved cubes

The global motion preserves two of the five cubes. They share only green V3 and magenta V6. The other preserved orbit is V9 → V10 → V17 → V18 → V19 → V14 → V9. These are cell indices. No RGB labels or modulo-nine rule are extended to V9–V20. Each of the five cubes contains all three V visits of 32 paths per face. Within the preserved pair, another 96 mixed paths start on a polar face and 192 on a nonpolar face.

The AI–010 study withheld vertex identities across ordered layers. The full adjacency and layer partition were supplied. Adjacency alone permits 48 RGB labelings per cube. On the reference cube, observing the specified motion and enforcing the numerical rule leaves six labelings. Anchoring V1 as black leaves one. The implementation checks all 40,320 assignments. Choosing black by convention differs from discovering an absolute color from adjacency.

### AI–019J · Inspiration and distance

The December 22 report connects color addresses and the internal graph metric. One, two and three changed channels correspond to two, four and six hops for the 28 reference pairs. Symmetries can carry the distinguished poles to other antipodal pairs. Historical credit counts for the four opposite pairs were sparse and did not establish a ranking. The current study rechecks the distances and keeps associations distinct from proof.

## Earlier pilot observations

The following values come from the recovered reports. The 014 benchmark does not rerun these stochastic training pilots.

In AI–008, 32 seeds of 240 queries used an imposed risk reversal. Contacts with V1–V8 and V9–V20 exchanged failure rates of 1% and 12%. Restricting navigation to RGB paths went from 81.98% to 40.44% success. A class-aware adaptive policy reached 79.24% and 77.84%. With equal 6.5% contact risk the same policies scored 58.91% and 58.65%, versus 59.24% and 58.18%. The policy had access to the relevant classes.

In AI–009, 16 seeds of 160 episodes switched the low-risk cube after 80 episodes. Unlabeled learning reached 92.54% versus 75.39% without memory. Under uniform vertex risk the corresponding rates were 73.28% and 73.01%. AI–010 found that transferred risk information could hurt when the pattern changed. These are simulated conditions. They do not imply that colors inherently improve navigation.

## What edition 014 adds

The complementary erasure decoder, black-only K substitution, ideal binary mixing, lane assignment, phase-dependent packet filter and activation-based question proposals are explicit engineering experiments. The original numerical map, triple rule, group sums, poles and face incidences remain fixed. No physical ink profile, hardware channel or cognitive mechanism was inferred.

## Earlier Lens editions

The active interface and guidance are in English. Historical documents, participant prompts, demonstrations, public API tokens and test fixtures retain their original languages for reproducibility. The English guide below points to the executable record.

| Edition | Scope |
|---|---|
| [001](lens.py)–[003](lens003.py) | Cube inference, periodic routing, evidence transfer, correction and alignment |
| [004](lens004.py)–[008](lens008.py) | Voluntary exchange, diagnosis, paired controls and hidden-pole tests |
| [009](lens009.py) | Open evidence workshop with no assigned participant roles |
| [010](lens010.py) | Persistent observations, recall and recursive question generation |
| [011](lens011.py) | Planning ahead, provenance and cooperative comparisons |
| [012](lens012.py) | Independent verification and global readout cost |
| [013](lens013.py) | Multiscale J/W transport and the ten cycles of the five-cube cell |
