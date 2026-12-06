# Phase 00 report — 2026-12-06

Phase 00 is partially completed. **G00 has not passed.** No separation or
production-readiness claim is made, and later model/data phases remain gated.

## Implementation and files

The [packet index](README.md) links primary-source retrieval hashes, the local
machine inventory, a source-rights audit, dependency policy, author questions,
decisions and gate status. The [metadata inspector](../../scripts/inspect_dnr_metadata.py)
streams local tar metadata without extracting files, executing upstream code or
opening media. It rejects traversal, duplicate members, links and oversized data.
The [tests](../../tests/test_research_metadata.py) cover selection reproducibility
and hostile archive handling. Existing specification, benchmark, research summary
and task ledger are synchronized with this packet.

Actual inspection of the official metadata archive found 6,000 training, 600
validation and 1,200 test scenes, with 268,607 events across 27 source families.
The 200 candidate test IDs are selected deterministically with manifest SHA-256s.
This does not establish waveform integrity, source permissions or split independence.

## Architectural decisions

Keep independent reproduction as a provisional preference. Do not label it exact
LiteCASS until missing architecture and training details are resolved. BandIt is
a distinct baseline: its configured mono inference and whole-output allocations
do not satisfy joint stereo or bounded-memory acceptance. No checkpoint was loaded.
Keep the current source license; third-party terms apply separately.

## Security and performance

Only research metadata was downloaded. No user media, cloud inference, training,
paid compute or external messages were used. Original metadata remains ignored
local evidence. Archive size and member bounds limit metadata processing; they
are not performance evidence for a future separation engine. A single metadata
transfer and host inventory do not justify training speed, quality or cost claims.

## Acceptance and remaining work

See the machine-readable [gate](gate.json). Complete source-event attribution
and permissions, establish a lawful model/data path, resolve or explicitly freeze
independent architecture choices, verify reference waveforms and leakage, obtain
licensed independent listening clips, approve reference hardware/stereo thresholds
and a pilot resource budget. Author questions are drafted and **not sent**.
Final binary licensing review belongs alongside acquisition and packaging; no
unreviewed FFmpeg, Qt or checkpoint artifact is approved for distribution.

The metadata-only selection is a candidate, not a frozen evaluation set. No full
training duration estimate is issued before an actual approved pilot measurement.

## Validation executed

- Full local suite: **72 passed**. Includes the unchanged plan fingerprint and
  401-task ledger consistency checks; no failing test was removed or weakened.
- Ruff: passed. MyPy: passed for all 13 configured source files.
- Re-ran the hardened inspector on the real 15,222,452-byte metadata archive;
  output matched the committed candidate record byte-for-byte.
- `git diff --check`: passed. These checks validate research tooling and
  foundation compatibility, not ML inference, audio quality or release readiness.
