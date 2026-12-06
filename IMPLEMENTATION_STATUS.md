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

- Implementation: primary-source investigation and six research/design documents;
  exact approved plan imported; source license preserved; numbered task ledger.
- Files: docs/research-foundation.md, model-specification.md, licensing-review.md,
  benchmark-protocol.md, risk-register.md, adr/0001-model-path.md, task-status.json;
  THIRD_PARTY_NOTICES.md, SECURITY.md, .gitignore, plan and this status file.
- Architecture: provisional Path B research; A remains open; no implicit BandIt
  substitution. See ADR 0001.
- Actual checks: read arXiv v1 full HTML; inspected pinned upstream READMEs and
  BandIt inference script; GitHub commit API; Zenodo artifact metadata/license;
  CPU/RAM/disk inventory; local FFmpeg version/build flags; `git diff --check`.
- Security/performance: no checkpoint deserialization, data download, training,
  paid resource provisioning or application telemetry; local GPL FFmpeg not bundled.
- Limitations: paper figures/source still need review; no author contact sent;
  missing model, rights and fixed benchmark evidence. No measured ML result.
- Acceptance: G00 **not passed**. Research metadata alone is insufficient.
- Remaining: source-corpus audit, trusted artifact, stereo compatibility, exact
  architecture unknowns, fixed test split, stereo limits and reference hardware.
- Next safe task: independent phase-01 infrastructure with tests.

## Phase 01 report

See the detailed [phase-01 evidence report](docs/phase-01-report.md). The current
package is a diagnostic foundation, not the phase-08 real separation CLI.
Source/wheel packaging of the foundation is not phase-15 desktop packaging.
