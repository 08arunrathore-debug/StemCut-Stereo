# Implementation status

Updated 2026-12-06. No separation model, desktop application, benchmark or
installable release exists yet. No phase is marked complete.

The original approved [plan](STEMCUT_STEREO_DEVELOPMENT_PLAN.md) is retained
verbatim. Its referenced PNG assets were not present in Downloads; text and
Mermaid remain available. [Task ledger](docs/task-status.json) enumerates every
numbered subtask and retains dependencies, evidence and blockers.

| Phase | Status | Gate / remaining work |
|---|---|---|
| 00 Research/rights | in_progress | G00 not passed: official artifact, complete rights, frozen benchmark/resources unresolved |
| 01 Foundation | in_progress | Tested Linux core/CLI foundations; G01 not passed: full runtime services and cross-platform evidence remain |
| 02 Dataset | blocked | G00/G01; no corpus acquired or licensed reference manifest frozen |
| 03 Model | blocked | G02; no real model/learning evidence |
| 04 Training | blocked | G02/G03; no trained checkpoint |
| 05 Evaluation | blocked | No validated checkpoint / held-out references |
| 06 Runtime | blocked | G05 |
| 07 Media engine | not_started | Requires verified interfaces; no separation processing yet |
| 08 Functional CLI | blocked | G07 and actual runtime; diagnostic scaffolding does not pass G08 |
| 09 Playback | blocked | G08 |
| 10 Desktop | blocked | G09 |
| 11 Projects/batch | blocked | G10 |
| 12 Export | blocked | G11 |
| 13 Hardening | not_started | Cross-cutting controls begin now; final gate requires actual product |
| 14 Acceptance | blocked | G13 |
| 15 Packaging | blocked | G14 and model/distribution rights |
| 16 Release | blocked | G15 and independent alpha/beta evidence |

## Phase 00 report

See the detailed [phase-00 report](docs/phase00/report.md) and
[machine-readable gate](docs/phase00/gate.json). Full paper and architecture-figure
review, metadata inspection, source-rights inventory and packaging policies are
recorded. The 200 candidate test IDs are reproducible; audio rights, waveform
integrity, independent listening material, model-path confirmation, benchmark
approval and pilot resources remain unresolved. G00 **has not passed**.
Validation: 72 tests passed; Ruff and MyPy passed; real metadata reinspection
matched the candidate selection byte-for-byte. No ML benchmark was executed.

No model/data phase should advance until the required evidence is available.

## Phase 01 report

See the detailed [phase-01 evidence report](docs/phase-01-report.md). The current
package is a diagnostic foundation, not the phase-08 real separation CLI.
Source/wheel packaging of the foundation is not phase-15 desktop packaging.
