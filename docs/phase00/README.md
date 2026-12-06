# Phase 00 evidence packet

Checked 2026-12-06. Phase 00 remains **in progress**; no later-phase implementation
is included in this change.

- [Source evidence](source-evidence.json): retrieval dates, revisions and SHA-256.
  Original paper, metadata archive and downloaded package metadata remain in
  ignored local research storage; they are not licensed by this repository.
- [Candidate test selection](candidate-test-selection.json): 200 deterministic
  official test-scene identities and their event-manifest digests. Derived from
  DnR v3 metadata by Karn Watcharasupat, Chih-Wei Wu and Iroro Orife, published by
  Netflix, [record 12658755](https://zenodo.org/records/12658755). Selection and
  hashes were added by StemCut. The metadata-derived selection is provided under
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), separately from
  this repository's source license. It contains no audio and does not prove
  source-level permissions, waveform integrity, source diversity or no leakage.
- [Development machine](development-machine.json): measured local resources and
  one metadata-transfer observation. No CPU/GPU inference speed is inferred.
- [Author questions](author-questions.md): concrete draft, **not sent**.
- [Data rights](data-rights.md), [dependency strategy](dependency-strategy.md),
  [research decisions](research-decisions.json), and [gate](gate.json).

No original audio or checkpoint has been acquired or loaded. Data generation,
inference, training, ONNX export and GUI work have not advanced during this phase.
