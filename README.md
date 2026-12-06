# StemCut Stereo

StemCut Stereo is a local, offline desktop application for three-stem stereo source separation: dialogue, music and sound effects.

> **Implementation status:** Repository initialized. No real separation model or measurable benchmark is implemented yet. Do not use the repository as evidence of production readiness.

## Current baseline

- Standalone repository initialized
- Source license: repository is licensed under PolyForm Noncommercial; third-party code, models and datasets require separate review
- LiteCASS official implementation and pretrained weights: not verified; no production checkpoint claim
- Candidate development alternative: BandIt v2 (Apache-2.0 code repository), pending model and data rights verification
- DnR v3 code repository: Apache-2.0; dataset/model rights remain separate

## Safety and scope

- Source media is not modified
- No cloud inference or account is required
- No telemetry or network data transfer is enabled
- No dummy or mock model may be used as a production inference backend
- Real separation support is blocked until a verified model artifact and benchmark are available

## Development plan

See `STEMCUT_STEREO_DEVELOPMENT_PLAN.md` for the approved implementation specification.
