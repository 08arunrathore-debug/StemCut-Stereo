# Risk register

| ID | Risk/blocker | Resolution/evidence required |
|---|---|---|
| R00 | No verified official LiteCASS checkpoint | Official release/terms or documented independent reproduction |
| R01 | Paper does not fix all implementation choices | Source/figure inspection; deviation ADR and author clarification if available |
| R02 | Candidate BandIt is not verified stereo/CPU release | Safe adapter, actual inference, independent stereo and CPU tests |
| R03 | Dataset and weight redistribution terms incomplete | Asset-level provenance/rights review; no automatic downloads |
| R04 | Training exceeds known local resources | Bounded smoke pilot, measured throughput and approved compute budget |
| R05 | Model quality gate cannot be inferred from paper | Frozen held-out benchmark and independent listening |
| R06 | Unsafe serialized checkpoints | Reject executable deserialization in application; reviewed conversion |
| R07 | GPL-enabled local FFmpeg not a shipping decision | Select exact redistributable build and notices/source obligations |
| R08 | Only Linux development machine available | Windows/macOS build, playback, export and installer verification |
| R09 | Plan refers to missing illustrative assets | Retain text/Mermaid; do not invent screenshots or visual evidence |

G00 and production readiness remain blocked. Independent phase-01 infrastructure
is permitted by the approved plan, but dependent model/data phases cannot pass.
