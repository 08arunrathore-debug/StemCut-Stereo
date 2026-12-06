# StemCut Stereo

StemCut Stereo is a local, offline desktop application for three-stem stereo source separation: dialogue, music and sound effects.

> **Implementation status:** Research and tested foundation code only. No real
> separation model, desktop application or measured separation benchmark exists.
> Do not use this repository as evidence of production readiness.

## Current baseline

- Strict versioned contracts for audio, models, jobs and export requests
- Diagnostic CLI and bounded-memory SHA-256 verification of inert model files
- Randomized contract/security tests, locked environment and CI definitions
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

See [implementation status](IMPLEMENTATION_STATUS.md), [development instructions](CONTRIBUTING.md)
and [model-path decision](docs/adr/0001-model-path.md). G00 is not passed; phase 01
infrastructure proceeds independently as explicitly allowed by the plan.

## Run the current foundation

Install uv from its official distribution, then:

```bash
uv sync --locked --group dev
uv run --locked stemcut --help
uv run --locked stemcut --version
uv run --locked stemcut doctor
```

`doctor` deliberately exits **2** while no approved backend is implemented. An
available FFmpeg executable is not evidence that separation or all codecs work.
Diagnostics do not create application directories or expose private absolute paths.
The current tool check trusts the local executable search path; this is not a
sandbox for hostile binaries. Desktop audio devices are not checked yet.

```bash
uv run --locked stemcut verify-model manifest.json /directory/containing/artifact
```

`verify-model` accepts a bounded, strict v1 JSON `ModelManifest` with model ID,
version, architecture, native sample rate, canonical stem order, stereo channels,
ONNX basename, exact size/SHA-256, license and provenance URL. Development-use
rights must be reviewed. It returns byte-integrity status only; it does **not**
activate the file, deserialize it, authenticate its author, validate ONNX operators,
or approve its inference quality. Use an externally trusted manifest. There is no
default checkpoint, implicit download, or fake `separate` command.

Python 3.12.16 is pinned for this foundation. Training and desktop dependency groups
remain intentionally empty until their model/platform decisions are validated.
