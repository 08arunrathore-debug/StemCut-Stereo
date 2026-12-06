# Data/model rights assessment

Checked 2026-12-06. This documents evidence and engineering use restrictions;
it is not a legal opinion or permission from the original rights holders.

## Inventory and distinctions

The [pinned DnR wiki license table](https://github.com/kwatcharasupat/divide-and-remaster-v3/wiki/Licenses)
was inspected at wiki revision `391dd60b24cf1c6ac8fe123d6e29cd93196d4886`.
The audited metadata has 27 source-family identifiers, 268,607 event rows and
6,000/600/1,200 train/validation/test scene identities. Counts are metadata
observations; no event audio or reference mixture was verified.

| Sources | Terms reported by primary sources | Engineering status |
|---|---|---|
| DnR v3 generated data/metadata | CC BY-SA 4.0 | Metadata research permitted with attribution; audio use conditional on constituent review |
| LibriSpeech | CC BY 4.0 | Candidate local research use; preserve attribution |
| Google OpenSLR TTS: SLR32/37/41/42/43/44/63/66/69/70/71–74/76–80/83/86 | CC BY-SA 4.0 | Candidate local research; preserve dataset identity/attribution and adaptation obligations |
| AISHELL-3, Ukrainian TTS | Apache-2.0 | Candidate research use; preserve notices |
| HUI German | CC0 | Candidate research use; retain provenance |
| Faroese BLARK SLR125 | CC BY 4.0, confirmed at OpenSLR | Candidate research use; preserve attribution |
| Kazakh SLR140 | CC BY-SA 3.0 | Candidate research; review version compatibility for redistributed derivatives |
| Arabic Speech Corpus, LaMIT | CC BY 4.0 per DnR wiki | Candidate research, original-version confirmation still required |
| JVNV/PJS | CC BY-SA 4.0 per DnR wiki | Candidate research, exact subset/version still required |
| Portuguese Edresson corpus | GitHub identifies corpus license CC BY 4.0 | Candidate research; exact corpus revision and attribution remain required |
| AudioCité French | Per-file BY/SA/NC/ND combinations in full original corpus; DnR claims a filtered commercial subset | **Uncertain/quarantined** until selected source files and filtering are verified |
| Malay Malaya-speech recordings | MIT software license does not establish rights to news/IIUM/Wattpad recordings | **Uncertain/quarantined** until original recording terms are verified |
| FSD50K effects | DnR reports CC0/CC BY 3.0 subset | Verify each original clip license/attribution; do not approve full Freesound corpus |
| FMA music | DnR lists BY/SA/CC0/public-domain and other selected open licenses | Per-track review; do not substitute an unrestricted license for the entire FMA corpus |

Speech families `indic` and `spanish` group multiple upstream subsets; a family
name alone cannot establish each event's license. The wiki's AudioCité link has
an SLR139 label but points to SLR129; the original SLR139 page was checked directly.
SLR61 is Spanish, not the Portuguese Edresson corpus. Do not infer corpus identity
from an unrelated numeric OpenSLR ID.

## Rights by operation

- **Copy/evaluate/adapt:** Only an identified permitted asset under its actual
  terms; preserve provenance, author, source, license/version and modification record.
- **Train:** Do not use quarantined or unreviewed events. The selection record
  does not license the audio or certify a rights-cleared training corpus.
- **Attribution:** Keep dataset and original per-track attribution where required.
  Keep metadata-derived records under their applicable terms, not PolyForm.
- **Redistribute data/adaptations:** BY/SA/Apache obligations apply independently.
  Do not release a generated stereo corpus without its own rights manifest.
- **Redistribute weights:** Not approved. Neither dataset ShareAlike nor an
  Apache code license alone settles trained-weight obligations. Obtain qualified
  review before any distribution where provenance/derivative status is uncertain.

## Model candidates

LiteCASS: No official artifact identified in the inspected paper, GitHub repository
search or HuggingFace model search on this date. This is a bounded search result,
not proof of worldwide absence. Independent reproduction is the proposed path.

BandIt: Code is Apache-2.0 at `d5563d9031e95fdaa3e5a73d5020b9a0df61adb6`;
Zenodo model record `12701995`, version v1, separately declares CC BY-SA 4.0.
The published config uses one input channel; channel-as-batch handling is not
joint stereo modeling. The tensor handler retains whole-file outputs, so it
does not establish the required long-file memory bound. Its original CUDA and
checkpoint-loading script will not be run as a trusted runtime. Rejected as a
drop-in production stereo model; no quality or measured-memory claim is made.

## Primary references

- [DnR license table](https://github.com/kwatcharasupat/divide-and-remaster-v3/wiki/Licenses)
- [AudioCité SLR139](https://www.openslr.org/139/)
- [Faroese SLR125](https://www.openslr.org/125/)
- [Portuguese corpus](https://github.com/edresson/TTS-Portuguese-Corpus)
- [BandIt config](https://github.com/kwatcharasupat/bandit-v2/blob/d5563d9031e95fdaa3e5a73d5020b9a0df61adb6/configs/models/bandit-mus64.yaml)
- [BandIt inference handler](https://github.com/kwatcharasupat/bandit-v2/blob/d5563d9031e95fdaa3e5a73d5020b9a0df61adb6/src/system/inference_handler.py)

Current result: metadata provenance established; per-event training/audio
clearance and trained-weight redistribution **not approved**. G00 cannot be
declared passed based only on the generated dataset's top-level license.
