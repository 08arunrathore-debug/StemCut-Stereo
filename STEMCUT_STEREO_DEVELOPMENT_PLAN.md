# StemCut Stereo
## End-to-end product development and implementation specification

**Document version:** 1.0  
**Prepared:** 5 December 2026  
**Status:** Proposed engineering plan; implementation not started  
**Delivery target:** Installable offline desktop application for real stereo dialogue, music and sound-effects separation  
**Primary target:** CPU-first inference; optional accelerators; model development performed separately  
**Platform priority:** Linux x64 development, Windows x64 release, macOS Apple Silicon release; macOS Intel conditional on test resources  
**Audience:** Product owner, software engineer, applied ML engineer and autonomous coding agent

![Conceptual illustration of stereo audio entering a compact processing module and separating into three waveforms](assets/stemcut-concept.png)

*Figure 1. Concept illustration previously created for the StemCut portfolio. This is not a trained model output or a working software screenshot.*

> **Release integrity rule:** A phase is complete only when its exit gate is demonstrably passed. No generated waveform, source-derived paper number, mock model, sample mixer, UI screenshot or successful build is evidence that the application performs real separation.

---

## Table of contents

- [A. Product scope and decisions](#a-product-scope-and-decisions)
- [B. System architecture and contracts](#b-system-architecture-and-contracts)
- [C. Repository and engineering standards](#c-repository-and-engineering-standards)
- [D. Implementation dependency map](#d-implementation-dependency-map)
- [Phase 00: Research, rights and model readiness](#phase-00-research-rights-and-model-readiness)
- [Phase 01: Repository and foundations](#phase-01-repository-and-foundations)
- [Phase 02: Dataset and benchmark construction](#phase-02-dataset-and-benchmark-construction)
- [Phase 03: Model implementation](#phase-03-model-implementation)
- [Phase 04: Training and checkpoint management](#phase-04-training-and-checkpoint-management)
- [Phase 05: Model evaluation](#phase-05-model-evaluation)
- [Phase 06: Inference export and optimization](#phase-06-inference-export-and-optimization)
- [Phase 07: Media and audio engine](#phase-07-media-and-audio-engine)
- [Phase 08: Functional CLI](#phase-08-functional-cli)
- [Phase 09: Playback and mixing](#phase-09-playback-and-mixing)
- [Phase 10: Desktop UI and UX](#phase-10-desktop-ui-and-ux)
- [Phase 11: Persistence and batch processing](#phase-11-persistence-and-batch-processing)
- [Phase 12: Audio, video and timeline export](#phase-12-audio-video-and-timeline-export)
- [Phase 13: Security, privacy and resilience](#phase-13-security-privacy-and-resilience)
- [Phase 14: System testing and acceptance](#phase-14-system-testing-and-acceptance)
- [Phase 15: Packaging and distribution](#phase-15-packaging-and-distribution)
- [Phase 16: Alpha, beta and release](#phase-16-alpha-beta-and-release)
- [E. Release gates, targets and estimates](#e-release-gates-targets-and-estimates)
- [F. Development agent execution protocol](#f-development-agent-execution-protocol)
- [G. Sources and open decisions](#g-sources-and-open-decisions)

---

# A. Product scope and decisions

## A.1 Problem and solution

Editors frequently inherit a finished stereo audio track with dialogue, score and effects already combined. Muting or attenuating the track affects all sources. Reconstructing an M&E (music and effects) bed for dubbing, replacing a music track or cleaning dialogue becomes difficult without the original stems.

StemCut is a focused local utility, not a general DAW. It estimates three independently editable stereo tracks from a mixed source. Users import a file, choose its audio stream, process it, audition and adjust stems, export them or replace the audio in a video. A separation model estimates the original sources; it cannot promise to recover the original production files exactly.

## A.2 User stories and v1.0 scope

| ID | User story | Release priority |
|---|---|---|
| US-01 | Import audio/video via file dialog or drag and drop, choose audio stream, inspect metadata | Required |
| US-02 | Separate dialogue, music and effects using a validated local model | Required |
| US-03 | Process without internet or GPU after provisioning | Required |
| US-04 | View original and output waveforms, play, pause, seek and loop | Required |
| US-05 | Independently mute, solo and adjust gain; compare original/reconstruction | Required |
| US-06 | Export three aligned WAVs, individual stems and customized mixes | Required |
| US-07 | Save/reopen project, locate missing source, preserve original files | Required |
| US-08 | Queue multiple files, track progress, cancel, recover from interruption | Required |
| US-09 | Export video with replacement or additional audio while preserving picture sync | Required |
| US-10 | Export aligned FLAC; optionally MP3 based on codec availability | Required / optional codec |
| US-11 | View model details, choose validated performance mode and audio device | Required |
| US-12 | Generate compatible NLE timeline files | Conditional on verified import; universal WAV workflow required |
| US-13 | Optional GPU execution | Conditional on supported hardware and equivalent quality |
| US-14 | Preview source video with synchronized mixed audio | Required for v1 video workflow; disable video audio duplication |
| US-15 | Import and verify a trusted model artifact without developer tooling | Required if model not bundled |

### Non-goals for v1

No cloud inference, mandatory account, subscription backend, remote database, multi-user server, real-time microphone separation, general audio editing suite, VST3/CLAP plugin, surround separation, AI dubbing or transcription. Browser/WASM is a later evaluation, not a verified deployment of LiteCASS. Automatic updates are optional and must never be required for offline operation.

## A.3 Format and capability policy

| Category | Initial target |
|---|---|
| Audio import | WAV, FLAC, MP3, AAC/M4A, OGG, subject to selected FFmpeg build |
| Video import | MP4, MOV, MKV, AVI, WebM, subject to actual container/codec detection |
| Audio export | WAV PCM16/24/float32, FLAC; MP3 where supported |
| Video export | MP4 target; stream copy when compatible, explicit transcode fallback |
| Channels | Stereo; mono through a documented conversion path; reject or explicitly downmix multichannel |
| Project file | Versioned `.stemcut` JSON manifest + local assets, indexed in SQLite |
| Timeline | NLE-specific adapters only after importer validation; aligned WAV default |

Extensions are not capability checks. Inspect real streams and validate codecs. Preserve source timebase, stream offsets and original channel metadata. Do not claim support for every format solely because FFmpeg is installed.

## A.4 Research foundation and assumptions

The existing research documents describe LiteCASS-K8 with 1.06M parameters and 0.72G MAC/s; a hierarchical pair of compact subband U-Nets; STFT-domain processing; and stereo dialogue, music and effects estimates. They report average SI-SDR 9.50 dB and CPU RTF 0.014 on the paper's Intel Xeon Platinum 8358P benchmark. These are **paper-reported numbers from the supplied research, not independently measured StemCut results**. The actual paper specification and benchmark methodology must be checked in Phase 00.

The research did not locate verified official LiteCASS weights. That does not prove they do not exist. The plan deliberately allows:

- **Path A:** Acquire a legally usable official implementation/checkpoint, validate it with the same independent test suite and retain attribution.
- **Path B:** Independently reproduce the architecture and training pipeline, with explicit deviations where the paper is underspecified. Name unreproduced or modified variants accurately.
- **Path C:** Use an appropriately licensed compatible stereo three-stem baseline for development or release only if clearly identified, not disguised as LiteCASS. BandIt v2 is a candidate, not a preapproved checkpoint.

DnR v3 and its spatialized evaluation variant are research foundations. The supplied research identifies CC BY-SA 4.0 for the generated dataset and Apache-2.0 for generation code, multilingual data across more than 30 languages and a roughly 47.4 GB validation/test archive. Verify exact release, source terms, download sizes and training split before use. ShareAlike does not automatically determine the legal status of trained weights; obtain appropriate licensing advice for redistribution if necessary. Do not infer commercial rights from public download availability.

## A.5 Proposed technology choices

| Layer | Choice | Reason / constraint |
|---|---|---|
| Core | Python 3.12 initially; exact supported patch pinned | Reusable ML and DSP code; verify dependency compatibility and security at implementation |
| Training | PyTorch; CUDA where suitable | Separate training environment from release |
| DSP | NumPy, SciPy, SoundFile | Testable PCM, resampling and file handling |
| Media | FFmpeg/FFprobe | Cross-format decode, stream inspection, encode/remux |
| Runtime | ONNX Runtime CPU | No training stack in normal inference bundle |
| GUI | PySide6 | Native desktop Qt; review LGPL/GPL/commercial distribution terms |
| Waveforms | PyQtGraph or custom Qt painting | Cache multiresolution min/max waveform levels |
| Playback | SoundDevice/PortAudio, isolated realtime callback | Shared sample clock; explicit device compatibility |
| Data | SQLite + versioned manifest and filesystem assets | Local persistence and transactional job records |
| Configuration | Pydantic/TOML, platformdirs where useful | Typed, validated configuration and app directories |
| Testing | Pytest, Hypothesis, pytest-qt, actual runtime integration | Generalization, GUI and real inference coverage |
| Quality | Ruff, MyPy, pre-commit | Maintainability |
| Packaging | PyInstaller one-folder first, platform installer | Avoid requiring installed Python; platform-specific testing |
| Dependencies | uv, lockfile, pinned build artifacts | Separate dev/training/runtime dependency groups |
| CI | GitHub Actions | Test and build per OS; dedicated GPU runner only when provisioned |

No required Node.js application stack or internet-hosted backend. Use current patched versions when implementing, not permanently fixed dates from this planning document.

---

# B. System architecture and contracts

## B.1 Component architecture

![System architecture showing UI, services, media engine, inference engine, local filesystem, SQLite and isolated workers](assets/system-architecture.png)

```mermaid
flowchart TB
  UI[PySide6 desktop UI] --> APP[Application services]
  CLI[CLI] --> APP
  APP --> JOB[Job scheduler and cancellation]
  APP --> PLAY[Playback and mixer]
  APP --> PROJECT[Project manager]
  JOB --> MEDIA[Media engine / FFmpeg worker]
  JOB --> ML[Inference worker / model backend]
  MEDIA --> ML
  ML --> RECON[Reconstruction and validation]
  RECON --> EXP[Export service]
  RECON --> PLAY
  PROJECT --> DB[(SQLite metadata)]
  PROJECT --> FS[(Local files and manifests)]
  ML --> REG[Verified model registry]
  EXP --> FS
  PLAY --> FS
```

Design boundaries: UI never performs inference on its main thread; application services orchestrate pure core contracts; model adapters do not invoke GUI code; FFmpeg runs through a constrained subprocess interface; the audio callback reads prepared buffers and performs only bounded realtime-safe work. The storage layer owns atomic publication and cache lifecycle. A separate worker process is preferred for long-running inference if thread isolation is insufficient or cancellation requires hard termination.

## B.2 End-to-end data path

![Media processing workflow from source stream through PCM, chunks, model, overlap-add, preview and export](assets/processing-pipeline.png)

```mermaid
flowchart LR
  A[Media file] --> B[Probe and select stream]
  B --> C[Decode and resample PCM]
  C --> D[Context-aware chunks]
  D --> E[Three-stem inference]
  E --> F[Overlap-add and restore timing]
  F --> G[Validate and publish stems]
  G --> H[Shared-clock playback]
  G --> I[Export audio or video]
  G --> J[Project manifest]
```

## B.3 Model architecture (conceptual)

![LiteCASS-inspired hierarchy showing the dialogue branch and the residual music/effects branch](assets/model-architecture.png)

```mermaid
flowchart TB
  X[Stereo PCM] --> S[Complex STFT]
  S --> SB[Subband rearrangement]
  SB --> U1[Compact U-Net stage 1]
  U1 --> D[Dialogue estimate]
  U1 --> R[Non-dialogue estimate]
  R --> U2[Compact U-Net stage 2]
  U2 --> M[Music estimate]
  U2 --> F[Effects estimate]
  D --> ID[Mask / inverse STFT]
  M --> IM[Mask / inverse STFT]
  F --> IF[Mask / inverse STFT]
  ID --> DW[Dialogue stereo]
  IM --> MW[Music stereo]
  IF --> FW[Effects stereo]
```

This is a conceptual description from the existing plan. Exact masking, residual computation, shared/channel-specific mask behavior, U-Net topology, frequency band arrangement and losses must be taken from a verified specification or explicitly recorded as an independent design decision. Preserve stereo cues as a measured goal, not a guarantee of the use of real-valued masks alone.

## B.4 Audio and model interface contract

| Field | Contract |
|---|---|
| Waveform | Float32, channels first `[C,T]`, finite samples; internal overrange may be allowed and tracked |
| Batch input | `[B,2,T]`; padded/masked or fixed-size chunks according to verified model |
| Batch output | `[B,3,2,T]` in fixed canonical order `dialogue`, `music`, `sfx` |
| Sample rate | Positive integer; registry declares actual model-native rate |
| Source mapping | Original rate, decoded rate, selected stream, start timestamp, integer sample count |
| Mono | Duplicate mono into stereo if validated; mark input mono, never imply recovered true stereo |
| Multichannel | User-approved downmix or explicit unsupported error; no silent channel truncation |
| Output | Exactly three sample-aligned finite stereo streams; validate before committing |
| Internal amplitude | Shared scale transformation applied consistently to mixture and stems; no per-stem normalization during inference |
| Export | Requested rate, bit depth, channel layout, clipping policy, timestamps and model provenance |
| Chunking | Model-specific context and hop, weighted normalization, deterministic trimming, cancellation at safe boundaries |

### Suggested typed interfaces

```python
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, Literal
import numpy as np

Stem = Literal['dialogue', 'music', 'sfx']

@dataclass(frozen=True)
class AudioSpec:
    sample_rate: int
    channels: int
    samples: int

@dataclass(frozen=True)
class MediaStream:
    path: Path
    stream_index: int
    spec: AudioSpec
    start_pts: int | None
    time_base: str | None

class SeparationBackend(Protocol):
    model_id: str
    model_version: str
    sample_rate: int
    def separate(self, batch: np.ndarray) -> np.ndarray:
        """Validated [B,2,T] to [B,3,2,T], canonical stem order."""
        ...
```

This is an illustrative interface, not implemented code. Public service contracts must additionally expose cancellation, progress and typed failures. Keep model-native details behind adapters rather than leaking one model's assumptions into every component.

## B.5 Storage and job state

![State diagram for a local separation job with failure and cancellation paths](assets/job-lifecycle.png)

```mermaid
stateDiagram-v2
  [*] --> Queued
  Queued --> Validating
  Validating --> Decoding
  Decoding --> Separating
  Separating --> Reconstructing
  Reconstructing --> Committing
  Committing --> Completed
  Queued --> Cancelled
  Validating --> Failed
  Decoding --> Failed
  Separating --> Failed
  Reconstructing --> Failed
  Committing --> Failed
  Validating --> Cancelled
  Decoding --> Cancelled
  Separating --> Cancelled
  Reconstructing --> Cancelled
  Failed --> Queued: explicit retry creates attempt
  Cancelled --> Queued: explicit retry creates attempt
  Completed --> [*]
```

A cancellation arriving during final atomic commit must resolve deterministically: either completion is published or no final result is published. Interrupted active jobs become recoverable/interrupted records on restart. Resume only from validated durable checkpoints; otherwise start a new attempt, without misrepresenting partial files as completed.

---

# C. Repository and engineering standards

## C.1 Repository structure

Use a separate `stemcut-stereo` repository. Do not embed training code or model assets in the portfolio website.

```text
stemcut-stereo/
├── src/stemcut/
│   ├── app/{main,bootstrap,settings,services}.py
│   ├── ui/{windows,screens,components,dialogs,themes,resources}/
│   ├── core/{contracts,configuration,exceptions,events}.py
│   ├── audio/{metadata,decoder,resampler,chunking,transforms,reconstruction}.py
│   ├── audio/{playback,mixer,waveform,buffer}.py
│   ├── inference/{registry,session,engine,optimization}.py
│   ├── inference/backends/{base,onnx,torch_dev}.py
│   ├── models/{interfaces,litecass,bandit}/
│   ├── jobs/{scheduler,worker,progress,cancellation}.py
│   ├── projects/{manager,manifest,storage,migrations}.py
│   ├── export/{stems,audio_mix,video,timeline}.py
│   ├── security/{paths,artifacts,subprocess,limits}.py
│   └── cli/{main,commands}.py
├── training/
│   ├── datasets/  augmentation/  losses/  configs/
│   ├── train.py  evaluate.py  export_onnx.py
│   └── manifests/  experiments/
├── benchmarks/{quality,performance,stereo,reports}/
├── tests/{unit,integration,model,regression,security,ui,e2e,fixtures}/
├── scripts/  packaging/  docs/  .github/workflows/
├── pyproject.toml  uv.lock  .gitignore  .pre-commit-config.yaml
├── LICENSE  THIRD_PARTY_NOTICES.md  SECURITY.md
└── README.md  CHANGELOG.md  IMPLEMENTATION_STATUS.md
```

Large datasets, user audio, local secrets, generated models, private training logs and generated packages stay out of Git. Store reproducibility manifests, licenses, checksums, code, configurations, synthetic fixtures and approved documentation. A public repository license is not a substitute for licensing third-party models.

## C.2 Coding and review rules

- Use typed interfaces and dependency injection for file systems, clocks, model adapters and job events. Prefer small deterministic pure functions for DSP math.
- Use schema versions for manifest, model registry and database; no silent incompatible upgrades.
- Keep training-only packages out of runtime dependencies. Lock OS-specific wheels and verify checksums when supported.
- Each feature has tests at the appropriate layer; mock backends are allowed for isolated tests only and must never be release defaults.
- Do not hardcode filenames, timings, sample rates, fixture paths or model values to make tests pass. Use property-based and randomized coverage.
- Never write private media or paths to default telemetry. Debug logs are opt-in and sanitized.
- Document all external dependencies, versions, known limitations and architecture decisions. Keep release evidence tied to a commit, model hash, dataset hash and hardware.
- Use branches/PRs or reviewed incremental commits. Do not bypass failing CI, weaken assertions or mark blocked work complete.

## C.3 Task status schema

Each task in the following plan is a parent with numbered substeps. Maintain a tracker with `id`, `title`, `depends_on`, `status`, `owner`, `commit`, `tests`, `evidence`, `blocker`, `next_action`. Allowed statuses: `not_started`, `in_progress`, `blocked`, `implemented_unverified`, `verified`, `deferred_approved`. A deferred optional feature is not a successful test result.

---

# D. Implementation dependency map

![Phase dependency map showing research and foundations, model path, CLI, desktop product and release gates](assets/phase-roadmap.png)

```mermaid
flowchart TD
  P00[00 Research and rights] --> P01[01 Engineering foundation]
  P01 --> P02[02 Dataset and benchmark]
  P02 --> P03[03 Model implementation]
  P03 --> P04[04 Training]
  P04 --> P05[05 Model evaluation]
  P05 --> P06[06 Runtime optimization]
  P06 --> P07[07 Media engine]
  P07 --> P08[08 Working CLI]
  P08 --> P09[09 Audio playback]
  P09 --> P10[10 Desktop UI]
  P10 --> P11[11 Projects and batch]
  P11 --> P12[12 Export integration]
  P12 --> P13[13 Security review]
  P13 --> P14[14 System acceptance]
  P14 --> P15[15 Packaging]
  P15 --> P16[16 Beta and release]
  P00 -. licensed checkpoint path .-> P05
  P01 -. independent fixtures / early media spike .-> P07
```

**Critical path:** model rights → real trained checkpoint → fixed held-out benchmark → actual runtime → complete CLI → complete desktop application → packaged release. A legally usable pretrained model can shorten training/reproduction work, but cannot skip independent evaluation. An early media or UI spike is allowed once interfaces are stable; it cannot satisfy the actual model gate. Security, privacy, tests and license checks are cross-cutting from Phase 00; Phase 13 is final hardening, not the first time they are considered.

---
# Phase 00: Research, rights and model readiness

**Objective:** Establish a reproducible, lawful model path and freeze the evaluation protocol before investing in the product.  
**Dependencies:** None.  
**Exit evidence:** Research specification, license matrix, model acquisition/reproduction decision, benchmark protocol and documented blockers.

## 00.1 Primary research verification

### Task SC-00.01 — Recover the complete architecture specification
- [ ] SC-00.01.1 Retrieve the complete LiteCASS paper, version/date, figures, tables, supplementary material and author-provided links; retain source references.
- [ ] SC-00.01.2 Extract the native sample rate, FFT size, hop, window, padding, subband mapping, channels, encoder/decoder depths, separable convolutions, mask application and reconstruction details.
- [ ] SC-00.01.3 Extract training segment duration, batch size, optimizer, schedule, loss, augmentation, data splits and evaluation methodology where stated.
- [ ] SC-00.01.4 Mark each field as published, author-confirmed, inferred, independently chosen or unknown; never fabricate values to complete the spec.

### Task SC-00.02 — Determine checkpoint availability
- [ ] SC-00.02.1 Inspect official paper links, author repositories, model cards, releases and checksums; record date and exact identifiers.
- [ ] SC-00.02.2 If missing, contact authors with concise questions on weights, implementation, hyperparameters and redistribution terms; do not block unrelated scaffolding indefinitely.
- [ ] SC-00.02.3 Evaluate BandIt v2 or another compatible baseline for three-source stereo outputs, sample-rate requirements, memory, license and artifact safety.
- [ ] SC-00.02.4 Record decision Path A, B or C; if only a development-use model exists, distinguish development permission from distribution permission.

## 00.2 Data, model and application rights

### Task SC-00.03 — Build rights/provenance inventory
- [ ] SC-00.03.1 Enumerate DnR v3 splits, upstream component corpora, generation code, evaluation mixtures and source-specific terms; verify version and mirrors.
- [ ] SC-00.03.2 Evaluate permissions for copying, training, modifications, evaluation, attribution and redistribution separately for each asset.
- [ ] SC-00.03.3 Document whether trained weights may be redistributed; seek qualified licensing review where unclear. Do not assume that dataset license automatically determines weight license.
- [ ] SC-00.03.4 Record approved/not-approved/uncertain status, source URL, license file, version, date and obligations for each asset; quarantine unknown rights.

### Task SC-00.04 — Review shipping dependencies
- [ ] SC-00.04.1 Select FFmpeg build configuration; inspect enabled components, licenses and codec distribution constraints.
- [ ] SC-00.04.2 Review Qt/PySide6, ONNX Runtime, NumPy/SciPy, PortAudio, PyInstaller and transitive notices; select license-compliant packaging strategy.
- [ ] SC-00.04.3 Decide project source-code license with owner; avoid implying third-party assets are covered by it.
- [ ] SC-00.04.4 Document acquisition method, model checksum mechanism, third-party notices and distribution restrictions.

## 00.3 Feasibility measurement plan

### Task SC-00.05 — Freeze evaluation design
- [ ] SC-00.05.1 Define reference consumer CPUs (one minimum-class and one recommended-class system), OS, RAM, power mode and thread counts.
- [ ] SC-00.05.2 Freeze held-out clean reference mixtures and independent real-world licensed listening clips; define scoring and per-stem reporting before tuning.
- [ ] SC-00.05.3 Define SI-SDR/SI-SDRi conventions, silence exclusion rules, stereo metrics, RTF measurement and end-to-end resource measurement.
- [ ] SC-00.05.4 Define candidate acceptance thresholds from section E and document the rationale; revisions require explicit owner approval and comparison against original thresholds.

### Task SC-00.06 — Budget and risk review
- [ ] SC-00.06.1 Measure available disk, GPU type/VRAM, internet bandwidth and quota; estimate archive/extraction/storage overhead.
- [ ] SC-00.06.2 Approve small pilot compute budget before full training; estimate full GPU hours only from observed throughput.
- [ ] SC-00.06.3 Record fallback if checkpoint, rights, training or quality gates fail: research-only build, compatible validated alternative or pause release.

**Deliverables:** `docs/research-foundation.md`, `docs/model-specification.md`, `docs/licensing-review.md`, `docs/benchmark-protocol.md`, `docs/risk-register.md`, `docs/adr/0001-model-path.md`.

**Exit gate G00:** A lawful development model path exists; paper details and unknowns are documented; data and benchmark protocol are fixed. Commercial redistribution stays blocked until rights are resolved. Do not mark training or quality as passed based on this gate.

---

# Phase 01: Repository and foundations

**Objective:** Build a reproducible, modular codebase with testable interfaces.  
**Dependencies:** G00 for model-specific decisions; infrastructure may be developed in parallel.  
**Exit evidence:** Locked environments, typed contracts, CI and functional CLI scaffolding on target development systems.

## 01.1 Project initialization

### Task SC-01.01 — Create standalone repository
- [ ] SC-01.01.1 Initialize approved repository, `src` layout, package metadata, README, changelog, contribution/security policy and ignore rules.
- [ ] SC-01.01.2 Create issue/PR templates and `IMPLEMENTATION_STATUS.md` with task IDs and evidence fields.
- [ ] SC-01.01.3 Add license placeholders only until owner approval; add actual third-party notices from Phase 00.
- [ ] SC-01.01.4 Protect generated, private or large data paths from accidental commit; add secret and artifact-size checks.

### Task SC-01.02 — Define reproducible environments
- [ ] SC-01.02.1 Select a supported Python patch release compatible with PyTorch, ONNX Runtime, Qt and packaging; pin interpreter version.
- [ ] SC-01.02.2 Configure `uv` and dependency groups `core`, `desktop`, `train`, `dev`; provide platform-specific optional GPU packages without installing them by default.
- [ ] SC-01.02.3 Lock dependencies and document clean installation, update and rollback commands.
- [ ] SC-01.02.4 Detect FFmpeg/FFprobe and audio device availability; show actionable missing-dependency errors rather than silent fallback.

## 01.2 Contracts and services

### Task SC-01.03 — Implement core contracts
- [ ] SC-01.03.1 Implement `AudioSpec`, `MediaStream`, `ModelManifest`, `SeparationRequest`, `StemSet`, `ExportRequest`, `JobProgress` and validated settings.
- [ ] SC-01.03.2 Define model backend protocol, filesystem abstraction, job/event protocol, cancellation token and typed error taxonomy.
- [ ] SC-01.03.3 Validate channel count, shape, finite values, stem ordering, sample rates, IDs and versions at module boundaries.
- [ ] SC-01.03.4 Add contract tests for invalid data, arbitrary lengths, unknown fields, serialization and future schema handling.

### Task SC-01.04 — Establish runtime foundation
- [ ] SC-01.04.1 Implement platform-aware application/cache/data directories and controlled temporary directories.
- [ ] SC-01.04.2 Implement local structured logs, redaction, error mapping and optional diagnostic export.
- [ ] SC-01.04.3 Add CLI entry point (`stemcut --help`, `--version`, `doctor`) and Qt bootstrap without pretending to process audio yet.
- [ ] SC-01.04.4 Add environment checks for runtime version, dependency version, writable directories, model availability and device capabilities.

## 01.3 Engineering automation

### Task SC-01.05 — Quality pipeline
- [ ] SC-01.05.1 Configure Ruff, MyPy, Pytest, Hypothesis, coverage and pre-commit.
- [ ] SC-01.05.2 Set deterministic random seeds for test fixtures; distinguish unit mocks from real runtime tests.
- [ ] SC-01.05.3 Configure CI for Linux, Windows and macOS; use OS-specific dependency setup and test skip reasons.
- [ ] SC-01.05.4 Add dependency/security audit, artifact checks, and automated test result uploads; no release secrets for untrusted PRs.

**Deliverables:** Repository, `pyproject.toml`, `uv.lock`, core contracts, CLI entry point, CI workflows, foundational test suite.

**Exit gate G01:** Fresh clone installs reproducibly on supported dev OS; CLI diagnostic output is truthful; contract tests and CI pass; no model or UI feature is falsely claimed implemented.

---

# Phase 02: Dataset and benchmark construction

**Objective:** Construct traceable and reproducible stereo training data and untouched evaluation splits.  
**Dependencies:** G00 and G01.  
**Exit evidence:** Versioned datasets/manifests, deterministic generator, valid reference stems and data leakage audit.

![Dataset pipeline from authorized source corpora to grouped split and stereo training/evaluation examples](assets/dataset-pipeline.png)

## 02.1 Acquisition and integrity

### Task SC-02.01 — Acquire verified corpora
- [ ] SC-02.01.1 Implement resumable acquisition manifest with source URL, release version, expected hash/size, license and required free space.
- [ ] SC-02.01.2 Confirm DnR v3 training mirror; supplied research marks the Zenodo multilingual training archive corrupted. Use recommended mirror only after verifying current integrity.
- [ ] SC-02.01.3 Implement bounded extraction, path-traversal prevention, checksum verification and failure cleanup.
- [ ] SC-02.01.4 Inventory missing/corrupt files; never silently skip data and claim complete acquisition.

### Task SC-02.02 — Index source assets
- [ ] SC-02.02.1 Probe audio properties, speaker/language IDs where provided, scene/source identifiers, licenses and duration.
- [ ] SC-02.02.2 Index dialogue, music and effects; track vocal music and speech-like effects distinctly when metadata allows.
- [ ] SC-02.02.3 Detect duplicates and near-duplicate source identities; flag mixed or mislabeled source files for review.
- [ ] SC-02.02.4 Export dataset inventory with counts, duration, channel/rate distribution and rights exclusions.

## 02.2 Split and stereo generation

### Task SC-02.03 — Prevent data leakage
- [ ] SC-02.03.1 Assign grouped splits by source recording, speaker/music track/scene as applicable before creating augmented mixtures.
- [ ] SC-02.03.2 Retain official evaluation split where required; do not reuse evaluation references for training or tuning.
- [ ] SC-02.03.3 Hash split manifests and run exact/near-duplicate checks across partitions.
- [ ] SC-02.03.4 Freeze test split and ensure training code cannot access it by default.

### Task SC-02.04 — Construct stereo examples
- [ ] SC-02.04.1 Decode/resample authorized sources at model-native rate using one consistent signal convention.
- [ ] SC-02.04.2 Implement configurable stereo panning, inter-channel gain/delay, room response, reverberation and loudness distributions, matching paper methodology where known.
- [ ] SC-02.04.3 Preserve true stereo sources where licensed and suitable; do not discard spatial cues with an accidental mono conversion.
- [ ] SC-02.04.4 Construct mixture as sum of aligned stems; apply shared amplitude/loudness transformations consistently to mixture and targets.
- [ ] SC-02.04.5 Generate overlap, silent regions, absent-source, quiet speech, crowd, dense effects and vocal-music scenarios; preserve labels and seed.

## 02.3 Efficient loading and validation

### Task SC-02.05 — Implement dataset loader
- [ ] SC-02.05.1 Implement lazy segment sampling from indexed files, deterministic worker seeds, train-only augmentation and bounded caching.
- [ ] SC-02.05.2 Implement aligned cropping/padding, batch collation and masks for variable lengths according to model contract.
- [ ] SC-02.05.3 Verify throughput under realistic disk/worker settings; avoid entire archive loading into RAM.
- [ ] SC-02.05.4 Record dataset fingerprint and sampling configuration in every experiment.

### Task SC-02.06 — Validate reference data
- [ ] SC-02.06.1 Test channel and sample alignment, finite values, mixture consistency, deterministic seed and no unauthorized files.
- [ ] SC-02.06.2 Inspect actual examples by listening and checking channel correlation, clipping and label quality.
- [ ] SC-02.06.3 Build at least 200 varied held-out scenes as proposed evaluation minimum; define subgroup counts and missing-source scoring policy.
- [ ] SC-02.06.4 Create separately licensed real-world listening set and small synthetic CI fixtures; no training/test cross-use.

| Data milestone | Proposed size | Purpose |
|---|---:|---|
| Smoke | 100–500 mixtures | Loader/contract validation |
| Pilot | 5,000–10,000 sampled segments | Throughput and learning test |
| Development | 50,000+ sampled segments | Iteration, subject to compute |
| Full training | Rights-cleared corpus with measured sampling strategy | Reproduce/evaluate model |
| Test | ≥200 varied held-out scenes + independent listening set | Fixed evaluation |

These are engineering proposals, not verified paper dataset counts. Determine actual train/validation sizes in the approved configuration.

**Deliverables:** Download/extraction scripts, source/split manifests, dataset loader, stereo generator, fixture corpus, dataset card, integrity and leakage reports.

**Exit gate G02:** Reproducible input/reference mixtures, validated provenance, no detected cross-split leakage, enough disk/throughput for pilot training and frozen test set. Missing rights block use of affected assets.

---

# Phase 03: Model implementation

**Objective:** Reproduce a real stereo three-stem model and verify numerical contracts before expensive training.  
**Dependencies:** G01, G02, verified architecture spec; pretrained Path A may replace reproduction tasks with documented validation.  
**Exit evidence:** Model code, configuration, architecture trace, parameter/MAC report and tiny-dataset overfit.

## 03.1 DSP and architecture primitives

### Task SC-03.01 — Implement model transforms
- [ ] SC-03.01.1 Implement stereo STFT/ISTFT using explicitly declared FFT, hop, window, centering and padding; use model-native sample rate.
- [ ] SC-03.01.2 Implement reversible subband rearrangement including non-divisible frequency-bin behavior and exact shape mapping.
- [ ] SC-03.01.3 Verify identity reconstruction, length restoration and complex phase handling across random input lengths, short clips and silence.
- [ ] SC-03.01.4 Record numerical tolerance and actual measured reconstruction errors in tests.

### Task SC-03.02 — Build reusable network blocks
- [ ] SC-03.02.1 Implement encoder/decoder blocks, separable convolutions, skip connections, normalization and activation per spec.
- [ ] SC-03.02.2 Implement padding/cropping and stride behavior; retain exact temporal/frequency dimensionality at decoder output.
- [ ] SC-03.02.3 Validate forward/backward gradients, train/eval modes and mixed precision support.
- [ ] SC-03.02.4 Derive parameter count and MACs using documented counting convention; compare to published K8 numbers without manipulating counts.

## 03.2 Hierarchical separation

### Task SC-03.03 — Stage one dialogue estimator
- [ ] SC-03.03.1 Implement stage one input representation and output masks exactly as verified or mark independent design deviations.
- [ ] SC-03.03.2 Estimate dialogue and non-dialogue residual; specify whether residual is independently predicted or mixture subtraction.
- [ ] SC-03.03.3 Validate spectral/time-domain mask application, shape and channel behavior; test absent dialogue and dialogue-only input.

### Task SC-03.04 — Stage two music/effects estimator
- [ ] SC-03.04.1 Implement stage two input derived from predicted non-dialogue; ensure training matches inference conditions.
- [ ] SC-03.04.2 Produce music and effects estimates and reconstruct all three stereo stems.
- [ ] SC-03.04.3 Validate canonical output ordering, lengths and finite values; no duplicated stems, placeholder silence or source passthrough disguised as separation.
- [ ] SC-03.04.4 Implement optional mixture consistency only as an experiment; measure bleed and quality before enabling.

## 03.3 Losses and initial verification

### Task SC-03.05 — Implement training objectives
- [ ] SC-03.05.1 Confirm the paper's waveform L1 objective and exact weighting; implement as baseline.
- [ ] SC-03.05.2 Add optional spectral, stereo and consistency objectives behind explicit config flags; baseline remains reproducible.
- [ ] SC-03.05.3 Verify finite gradients, missing-source handling and stable reduction over channels, stems and masks.
- [ ] SC-03.05.4 Record loss coefficients and any architecture deviations in experiment metadata.

### Task SC-03.06 — Run controlled learning checks
- [ ] SC-03.06.1 Test single and batched forwards, backwards, supported lengths, silence, mono duplication and asymmetric stereo examples.
- [ ] SC-03.06.2 Overfit a small reference dataset and compare predictions with known stems; measure learning rather than only loss plumbing.
- [ ] SC-03.06.3 Verify serialization round trip and restored predictions with a safe state dictionary or approved format.
- [ ] SC-03.06.4 Profile one forward/backward pass and estimate activation memory; document deviations from the paper's complexity.

Illustrative extension, not part of the verified LiteCASS objective:

```text
L_total = L_waveform + λ_spectral L_spectral
                    + λ_stereo L_stereo + λ_consistency L_consistency
```

**Deliverables:** `src/stemcut/models/litecass/`, model configs, tests, architecture decision log, complexity report, tiny-set experiment artifacts.

**Exit gate G03:** Genuine trainable model returns three valid estimates; identity DSP tests pass; tiny-set overfit demonstrates learned separation; paper-reproduction fidelity and deviations are documented. A compatible pre-trained path may bypass reproduction only with actual adapter/forward and provenance checks.

---

# Phase 04: Training and checkpoint management

**Objective:** Produce a reproducible, rights-cleared checkpoint selected on validation quality.  
**Dependencies:** G02/G03; licensed Path A can substitute checkpoint provenance and loading checks.  
**Exit evidence:** Valid checkpoint and full reproducibility record, not merely a completed training script.

## 04.1 Training runner

### Task SC-04.01 — Build training configuration and loop
- [ ] SC-04.01.1 Define validated YAML config for architecture, data, native sample rate, segment length, optimizer, schedule, precision, seed, devices, gradient clipping and losses.
- [ ] SC-04.01.2 Implement training/validation loops, gradient accumulation, precision/scaler logic, metrics and checkpoint best-selection.
- [ ] SC-04.01.3 Log per-stem losses and metrics, learning rate, step time, GPU/RAM, epochs and data fingerprint without raw private audio.
- [ ] SC-04.01.4 Use device-aware fallback for development; never assume free hosted GPU quotas will sustain full training.

### Task SC-04.02 — Reproducible checkpoint and recovery
- [ ] SC-04.02.1 Persist model state, optimizer/scheduler/scaler state, epoch/step, seeds and config/data/commit fingerprints.
- [ ] SC-04.02.2 Write checkpoints atomically with integrity hashes and retention policy; isolate trusted training-only checkpoint formats.
- [ ] SC-04.02.3 Implement resume and compare interrupted versus uninterrupted run within documented determinism tolerance.
- [ ] SC-04.02.4 Implement weight export without untrusted executable serialization; document which artifacts are permitted in runtime.

## 04.2 Pilot and staged training

### Task SC-04.03 — Pilot resource estimate
- [ ] SC-04.03.1 Train a small pilot on selected GPU using approved data and compare loader utilization, memory, samples/sec and step latency.
- [ ] SC-04.03.2 Estimate full training GPU hours, storage and cost from actual pilot; record quota interruptions and budget cap.
- [ ] SC-04.03.3 Establish target batch size and worker count from measured resource constraints; get approval before paid compute.

### Task SC-04.04 — Train baseline and full model
- [ ] SC-04.04.1 Run controlled tiny-set experiment T1 and small-data experiment T2; resolve numerical/learning issues before scaling.
- [ ] SC-04.04.2 Train baseline T3 on development split, compare a compatible reference model using validation data only.
- [ ] SC-04.04.3 Scale to authorized multilingual data T4; monitor per-stem metrics and overfitting; retain reproducible config.
- [ ] SC-04.04.4 Run stereo/difficult-scene experiments T5 and optional fine-tuning T6; ablate changes individually.
- [ ] SC-04.04.5 Freeze T7 best validation checkpoint and all associated manifests; never select by held-out test performance.

## 04.3 Checkpoint governance

### Task SC-04.05 — Model card and provenance
- [ ] SC-04.05.1 Document training data versions/rights, architecture variant, preprocessing, training configuration and observed limitations.
- [ ] SC-04.05.2 Record SHA-256, size, runtime compatibility, commit and date; mark model status candidate/approved/rejected/revoked.
- [ ] SC-04.05.3 Document the legal distribution path and permission status separately from technical quality.
- [ ] SC-04.05.4 Store large checkpoint in an approved artifact location; no secrets, private training clips or unrestricted user media in Git.

**Deliverables:** `training/train.py`, configuration schema, experiment logs, resume tests, resource report, candidate checkpoint, model card.

**Exit gate G04:** Candidate checkpoint can be loaded and reproduced or traced to verified official weights; real inference produces three estimates; validation learning is documented; provenance and model rights known or explicitly restricted to research. No release until G05/G06 and rights gate pass.

---

# Phase 05: Model evaluation

**Objective:** Quantify separation quality, robustness and stereo preservation with fixed tests and listening evidence.  
**Dependencies:** G04 or legally usable candidate model and G02 benchmark.  
**Exit evidence:** Reproducible per-stem quality and performance report, listening results and decision.

## 05.1 Objective quality

### Task SC-05.01 — Implement benchmark harness
- [ ] SC-05.01.1 Load frozen benchmark manifest, reference stems, model hash and processing config; reject changed split or unsupported reference layout.
- [ ] SC-05.01.2 Implement SI-SDR and SI-SDR improvement per stem/channel using a documented aggregation convention; handle silent reference segments explicitly.
- [ ] SC-05.01.3 Compute speech intelligibility metric (STOI where appropriate), spectral artifacts/bleed proxies, reconstruction error and clipping; label proxy limitations.
- [ ] SC-05.01.4 Compare against original mixture and approved reference backend; report per-scene and per-stem results, counts, medians, tails and failure cases.

### Task SC-05.02 — Stereo metrics
- [ ] SC-05.02.1 Implement ILD, ITD and inter-channel coherence comparisons on valid regions, with reference definitions and documented windows.
- [ ] SC-05.02.2 Test panned speech, asymmetric effects, wide music and correlated/uncorrelated stereo signals.
- [ ] SC-05.02.3 Quantify stereo-image drift and residual bleed; define tolerance based on benchmark and listening results before release.

## 05.2 Performance and resource measurement

### Task SC-05.03 — CPU/GPU benchmark
- [ ] SC-05.03.1 Measure cold start, warm inference, end-to-end time, RTF, peak process-tree RAM, disk use and model bytes on declared hardware.
- [ ] SC-05.03.2 Measure different clip lengths, thread counts and device types; use warm-up and repeated runs, report median and tails.
- [ ] SC-05.03.3 Separate decode/resample/STFT/inference/reconstruction/export costs; never compare end-to-end against paper-only inference without labeling.
- [ ] SC-05.03.4 Record environment (CPU model, cores, RAM, OS, runtime version, thread count, energy mode, model hash).

## 05.3 Listening and failure analysis

### Task SC-05.04 — Real-world listening protocol
- [ ] SC-05.04.1 Select rights-cleared examples with overlapping dialogue/music, vocal music, quiet speech, multiple speakers, crowds, action, hard-panned sounds and compression.
- [ ] SC-05.04.2 Randomize/blind candidate versions and level-match previews without altering export data; evaluate dialogue clarity, bleed, missing content, musical artifacts and stereo damage.
- [ ] SC-05.04.3 Record ratings and representative examples; get feedback from editors on M&E usefulness and actual editing tasks.
- [ ] SC-05.04.4 Group failures by source category; route retraining improvements to validation split, not repeated tuning on test set.

### Task SC-05.05 — Model acceptance decision
- [ ] SC-05.05.1 Compare results with initial/release thresholds in section E, reporting failures for each stem independently.
- [ ] SC-05.05.2 Decide accept for integration, retrain or stop; do not use strong average to conceal weak music/effects output.
- [ ] SC-05.05.3 Store JSON/CSV metrics, benchmark charts, logs, model card update and actual sample provenance.

**Deliverables:** Benchmark harness, frozen protocol, per-scene metric report, CPU/RAM report, listening rubric and model decision record.

**Exit gate G05:** Positive measured separation improvement per stem on aggregate, acceptable initial target quality and no unresolved catastrophic failure. Release thresholds remain mandatory for G16. If fail, return to model/data phases or select approved alternative and re-run evaluation.

---

# Phase 06: Inference export and optimization

**Objective:** Create a validated lightweight local inference backend without training dependencies in normal runtime.  
**Dependencies:** G05.  
**Exit evidence:** Verified FP32 ONNX artifact, parity tests, runtime benchmark and signed/hash-verified manifest.

## 06.1 Model conversion

### Task SC-06.01 — Export FP32 model
- [ ] SC-06.01.1 Load trusted checkpoint in controlled training environment and switch to evaluation mode.
- [ ] SC-06.01.2 Determine export boundary, opset, dynamic axes/fixed chunk strategy and supported CPU operators from actual library versions.
- [ ] SC-06.01.3 Export STFT/ISTFT internally only if supported and verified; otherwise keep DSP outside ONNX with exact equivalence.
- [ ] SC-06.01.4 Run ONNX checker, inspect model graph, reject unknown custom/external operations unless explicitly approved and secured.

### Task SC-06.02 — Numerical and perceptual parity
- [ ] SC-06.02.1 Run PyTorch and ONNX on identical fixed fixtures, seeds and preprocessing; compare outputs and per-stem quality with recorded tolerances.
- [ ] SC-06.02.2 Test lengths, batch shape, silence, missing sources, asymmetric stereo and chunk boundaries.
- [ ] SC-06.02.3 Re-run fixed quality subset and full gate where required; detect export-specific artifacts or stereo regressions.
- [ ] SC-06.02.4 Record exact runtime versions, opset and artifact hash; never accept conversion based only on successful export.

## 06.2 Runtime engine and performance tuning

### Task SC-06.03 — Model backend
- [ ] SC-06.03.1 Implement ONNX session lifecycle, explicit execution provider selection, input/output metadata checks and canonical result adapter.
- [ ] SC-06.03.2 Implement provider capability discovery; default CPU; optional GPU selection only when validated and installed.
- [ ] SC-06.03.3 Control intra/inter-op threads and session reuse; avoid oversubscription with concurrent jobs and UI playback.
- [ ] SC-06.03.4 Return typed errors for invalid model, unsupported operator/provider, out-of-memory and cancelled request.

### Task SC-06.04 — Optimize and compare variants
- [ ] SC-06.04.1 Benchmark graph optimization levels, thread counts, chunk/hop sizes and memory reuse on reference CPU.
- [ ] SC-06.04.2 Reduce needless copies and preallocate bounded buffers; profile peak process-tree RAM.
- [ ] SC-06.04.3 Evaluate INT8 quantization using authorized calibration samples where required; compare FP32 vs INT8 quality, stereo and latency.
- [ ] SC-06.04.4 Keep quantized variant only if measured benefits meet a predeclared quality tolerance. Otherwise ship FP32.

## 06.3 Model registry and offline provisioning

### Task SC-06.05 — Verified model manifest
- [ ] SC-06.05.1 Define registry fields: ID/version, architecture/variant, artifact format, SHA-256, file size, license, native rate, input/output names, shapes, stem order, chunk constraints, preprocessing, opset, supported providers, benchmark reference and approved status.
- [ ] SC-06.05.2 Implement trusted manifest signature/hash checking before model activation; validate model external-data paths and file size limits.
- [ ] SC-06.05.3 Support explicit bundled or local-import model installation; verify license and artifact integrity, never auto-execute model code.
- [ ] SC-06.05.4 Support safe model switching, version pinning per project, rollback and revocation without breaking offline users unexpectedly.

**Deliverables:** `training/export_onnx.py`, ONNX backend, model registry, approved artifact manifest, parity/benchmark reports, offline model install workflow.

**Exit gate G06:** Actual ONNX inference on CPU passes parity/quality checks, resource measurements meet integration targets, artifact provenance verified and production dependency group needs no PyTorch. No claims of 4 MB, WASM or particular CPU throughput without actual measurements.

---
# Phase 07: Media and audio engine

**Objective:** Reliably process arbitrary supported media into aligned stereo stems with bounded RAM and disk use.  
**Dependencies:** G01 and G06; decoder/DSP unit work may begin earlier.  
**Exit evidence:** Actual media-to-stems integration tests, timestamp tests, long-file resource benchmarks and error handling.

![Overlapping chunks and weighted reconstruction concept](assets/chunk-reconstruction.png)

## 07.1 Media probing and stream selection

### Task SC-07.01 — Implement metadata inspection
- [ ] SC-07.01.1 Invoke verified FFprobe through an argument-array subprocess, local path only, timeout, restricted protocols and bounded output; parse validated JSON.
- [ ] SC-07.01.2 Collect stream indexes, codec names, rate, channels/layout, duration, container/timebase, start timestamp, language/default disposition and video metadata; handle missing/estimated duration.
- [ ] SC-07.01.3 Detect no-audio files, encrypted/unsupported files, truncated headers, mislabeled extensions and attached-cover-art streams; report typed actionable errors.
- [ ] SC-07.01.4 Enumerate selectable audio streams without automatically assuming the first stream is the intended one. Preserve source path, stream mapping and offset metadata.

### Task SC-07.02 — Preflight source and resource limits
- [ ] SC-07.02.1 Check file readability, output directory permissions, existing exports, symlink/path policy and model compatibility before launching decode.
- [ ] SC-07.02.2 Estimate decoded PCM, three-stem cache, overlap buffers, temporary exports and free-space reserve; enforce configurable conservative limits when duration is unknown.
- [ ] SC-07.02.3 Handle supported mono conversion and explicit multichannel downmix with documented channel coefficients; reject unsupported channel layouts with explanation.
- [ ] SC-07.02.4 Check cancellation before starting subprocesses; retain original files read-only and prevent input/output collision.

## 07.2 Decode and normalize

### Task SC-07.03 — Decode selected audio
- [ ] SC-07.03.1 Construct FFmpeg command using explicit stream mapping, PCM float32 target and safe local protocols; avoid shell execution and user-supplied arbitrary arguments.
- [ ] SC-07.03.2 Decode incrementally to bounded buffers or temporary/memory-mapped files; enforce output byte/sample limits independent of unreliable duration metadata.
- [ ] SC-07.03.3 Track source timeline, initial offsets, gap/discontinuity policy, encoder priming and actual decoded sample count. Avoid treating container duration as exact samples.
- [ ] SC-07.03.4 Read stderr without deadlock, retain bounded diagnostics, kill process tree on cancellation/timeout and clean only owned temp paths.

### Task SC-07.04 — Resample and apply shared scaling
- [ ] SC-07.04.1 Implement band-limited resampling with explicit input/model rates, rational sample mapping and deterministic length rounding; preserve stereo pair alignment.
- [ ] SC-07.04.2 Handle streaming filter context across boundaries; verify no drift or dropped tail samples against offline reference.
- [ ] SC-07.04.3 Apply model-required normalization jointly across mixture channels and preserve inverse scaling parameters. Do not independently normalize estimated stems.
- [ ] SC-07.04.4 Test silence, near-zero signals, clipped source, DC bias, extreme amplitude and multiple source rates without division by zero or unexpected clipping.

## 07.3 Chunked separation and reconstruction

### Task SC-07.05 — Implement chunk scheduler
- [ ] SC-07.05.1 Read model manifest for chunk length, receptive-field context, required hop/alignment and valid input shape; choose validated overlap policy.
- [ ] SC-07.05.2 Generate deterministic starts/ends with padding at first/last chunk; handle shorter-than-one-chunk and non-divisible lengths.
- [ ] SC-07.05.3 Submit bounded batches to model backend and validate all three returned stems for shape, finiteness, order and expected duration.
- [ ] SC-07.05.4 Emit monotonic stage/chunk progress, cancellation checks and measured ETA; avoid accumulating entire audio or predictions in RAM.

### Task SC-07.06 — Weighted overlap-add
- [ ] SC-07.06.1 Apply suitable weights to overlapping valid regions, accumulate each stem and denominator consistently, and handle edges with nonzero weight coverage.
- [ ] SC-07.06.2 Normalize by summed weights, discard padding/context correctly, restore shared amplitude scaling and exact model-domain length.
- [ ] SC-07.06.3 Resample all three estimates to output rate using common mapping; trim/pad deterministically according to selected stream timing.
- [ ] SC-07.06.4 Evaluate seam artifacts against whole-clip inference where feasible; test boundary transients, quiet passages and long sequences. Treat optional mixture-consistency correction as a benchmarked variant only.

### Task SC-07.07 — Validate and commit stem assets
- [ ] SC-07.07.1 Write stems to per-job staging directory, initially float32 or validated lossless internal format; choose RF64/FLAC/split strategy before classic WAV size limits are exceeded.
- [ ] SC-07.07.2 Verify all outputs are readable, exactly three expected stems, finite, common rate/channels/sample count and correct time mapping. Measure peaks and flag anomalies rather than blindly normalizing.
- [ ] SC-07.07.3 Record checksums, model version/hash, source metadata, processing config, quality warnings and durations in a result manifest.
- [ ] SC-07.07.4 Publish final files only after validation, using atomic same-filesystem rename or safe staged commit; clean up partial outputs and recover interrupted commit state.

## 07.4 Engine integration and scale validation

### Task SC-07.08 — Public processing service
- [ ] SC-07.08.1 Implement `inspect_media`, `prepare_media`, `separate`, `validate_stems` and `publish_result` service calls with shared typed events and error taxonomy.
- [ ] SC-07.08.2 Keep engine independent from CLI/Qt/SQLite implementation; expose cancellation and staging lifecycle through interfaces.
- [ ] SC-07.08.3 Integrate real approved ONNX backend and actual FFmpeg executable in integration tests; test model and codec unavailability separately.
- [ ] SC-07.08.4 Process sub-second, short, hour-long and multi-hour media; measure peak memory/disk and confirm cancellation, exact sample alignment and non-modification of sources.

**Deliverables:** `audio/metadata.py`, decoder/resampler/chunker/reconstructor/validation modules, `inference/engine.py`, media service, integration suite, resource and alignment report.

**Exit gate G07:** Actual real-model pipeline handles supported media and fails safely on unsupported/malformed inputs. Exact output lengths and bounded memory verified, source files unchanged, partial jobs never reported complete.

---

# Phase 08: Functional CLI

**Objective:** Deliver the first genuinely usable end-to-end separation product before building the complete GUI.  
**Dependencies:** G06/G07.  
**Exit evidence:** Installable CLI and real mixed-media-to-three-stems command runs, including failure and offline tests.

## 08.1 Command surface and configuration

### Task SC-08.01 — Implement public CLI commands
- [ ] SC-08.01.1 Add `inspect`, `separate`, `mix`, `batch`, `benchmark`, `models list`, `models verify`, `models install` and `doctor` commands; validate arguments and provide help examples.
- [ ] SC-08.01.2 Implement explicit `--model`, `--device`, `--stream`, `--output`, `--sample-rate`, `--threads`, `--overwrite`, `--json` options with documented precedence and safe defaults.
- [ ] SC-08.01.3 Distinguish normal progress on stderr from machine-readable stdout JSON; use stable exit codes for invalid input, missing model, processing failure, cancellation and resource limits.
- [ ] SC-08.01.4 Support Unicode/spaces in paths, current directory, custom output directory and read-only source media.

### Task SC-08.02 — Integrate actual separation
- [ ] SC-08.02.1 Connect command parsing to the public processing service, model registry and validated runtime; do not introduce a second implementation.
- [ ] SC-08.02.2 Write three validated stems plus project/result report and preserve source mapping.
- [ ] SC-08.02.3 Handle Ctrl-C safely, cancel workers/processes, preserve last committed result and remove only owned incomplete staging files.
- [ ] SC-08.02.4 Test command runs with network disabled after model provisioning; reject missing/unverified models with explicit install instructions.

## 08.2 Basic export and batch command

### Task SC-08.03 — Mix and batch support
- [ ] SC-08.03.1 Implement deterministic linear-gain mix of validated stems with clipping policy and streaming output; share mixer math with future playback engine.
- [ ] SC-08.03.2 Implement basic sequential CLI batch runner, per-item result codes and summary; continue/stop-on-error option, safe names and no duplicate overwrites.
- [ ] SC-08.03.3 Reuse evaluation harness for `benchmark`, enforce frozen evaluation manifest and output machine-readable quality/performance data.
- [ ] SC-08.03.4 Verify command output can be opened by independent audio tools, filenames are predictable and error status is nonzero on failure.

### Task SC-08.04 — CLI documentation and release smoke
- [ ] SC-08.04.1 Write installation, model provisioning, format limitations, stream selection, separation, mix and troubleshooting instructions.
- [ ] SC-08.04.2 Package development CLI wheel/entry point and test in a clean environment with runtime dependencies only.
- [ ] SC-08.04.3 Run representative real inference on at least one supported CPU per release development OS; record model hash, commands and output evidence.

### Usage examples (planned command interface)

```bash
stemcut doctor
stemcut models list
stemcut inspect "input.mp4" --json
stemcut separate "input.mp4" --model litecass-k8 --device cpu --output ./output
stemcut mix ./output --dialogue 1.0 --music 0.0 --sfx 1.0 --output ./no-music.wav
stemcut batch ./videos --output ./processed
stemcut benchmark --model litecass-k8 --dataset ./benchmark
```

```text
output/
├── dialogue.wav
├── music.wav
├── sfx.wav
├── separation-report.json
└── project.stemcut
```

These commands are design targets, not currently available software. `litecass-k8` is valid only if such a validated model is installed.

**Deliverables:** CLI module, command schemas, help docs, integration tests and real output sample report.

**Exit gate G08 (working product milestone):** A user can install the CLI, select real media, run verified model inference, receive three synchronized audio stems, mix them and handle errors offline. No placeholders, mocks or pre-separated samples in the production path.

---

# Phase 09: Playback and mixing

**Objective:** Build a synchronized, responsive playback engine for audition and non-destructive mixing.  
**Dependencies:** G08.  
**Exit evidence:** Validated shared-clock audio engine, waveform cache, mixer tests and manual audio-device listening checks.

![Playback architecture with shared sample clock, gains, buffered reader and output stream](assets/playback-engine.png)

## 09.1 Audio device and transport

### Task SC-09.01 — Playback device abstraction
- [ ] SC-09.01.1 Enumerate actual output devices, supported channel layouts/rates and default device; handle unavailable or hot-unplugged device.
- [ ] SC-09.01.2 Open stereo output with validated configuration; resample preview data in a controlled worker when device rate differs.
- [ ] SC-09.01.3 Implement bounded ring buffer or prepared block queue; callback must not perform inference, blocking locks, filesystem reads or heavy allocations.
- [ ] SC-09.01.4 Track underruns, output errors, latency and stream shutdown; fail safely and keep UI operable.

### Task SC-09.02 — Shared transport and clock
- [ ] SC-09.02.1 Use one master sample cursor for all source/stem streams, with play, pause, stop and seek; no independently started per-stem players.
- [ ] SC-09.02.2 Flush/reprime buffers on seek, use generation tokens to discard stale queued blocks, and maintain deterministic resume position.
- [ ] SC-09.02.3 Implement loop start/end, region validation, end-of-stream behavior and transport events coalesced for UI updates.
- [ ] SC-09.02.4 Test equal alignment across tracks, rapid seek/pause and loop boundaries; measure drift over long playback.

## 09.2 Mixing and audition

### Task SC-09.03 — Shared mixer math
- [ ] SC-09.03.1 Define immutable per-track gain, mute, solo and master gain state; specify whether multiple solos are allowed and preserve gains when muted.
- [ ] SC-09.03.2 Implement linear gain/dB mapping and small gain ramps to avoid clicks; combine stems using finite float32 or appropriate accumulator precision.
- [ ] SC-09.03.3 Implement deterministic original-versus-reconstruction switch and presets: dialogue only, music only, effects only, remove music, M&E and custom mix.
- [ ] SC-09.03.4 Apply preview-only limiter or warning if enabled; ensure export follows explicit user settings and uses the same mix math. Never silently alter individual stem files.

### Task SC-09.04 — Peak meters and audio diagnostics
- [ ] SC-09.04.1 Compute peak/RMS summaries outside realtime critical path; throttle meter refresh and use nonblocking state transfer.
- [ ] SC-09.04.2 Provide clipping indicator, missing-stem warning and playback buffer status.
- [ ] SC-09.04.3 Test all mute/solo combinations, gain changes, clipping policy and sample-exact expected synthetic mixtures.

## 09.3 Waveform and video synchronization

### Task SC-09.05 — Multiresolution waveform cache
- [ ] SC-09.05.1 Stream per-channel min/max summaries into pyramidal waveform levels keyed by asset checksum and visualization settings.
- [ ] SC-09.05.2 Select display level based on viewport, zoom and timeline scale; avoid loading millions of samples for every redraw.
- [ ] SC-09.05.3 Implement region selection, zoom-to-fit, scroll, playhead and visible waveform cache invalidation on model reprocess.
- [ ] SC-09.05.4 Test arbitrary lengths, empty files, high-DPI resizing and responsive draw performance on long audio.

### Task SC-09.06 — Video preview synchronization
- [ ] SC-09.06.1 Select validated Qt multimedia or alternate local video decode path; disable native video audio when shared mixer supplies playback.
- [ ] SC-09.06.2 Map sample clock to source video timestamps, account for stream start offsets and variable frame rate; choose drift correction policy.
- [ ] SC-09.06.3 Support seeking, play/pause, loop and fallback when preview codec unsupported; show clear preview capability error while allowing valid audio export.
- [ ] SC-09.06.4 Measure A/V drift and responsiveness on multiple source containers and long playback; set acceptance tolerance in section E.

**Deliverables:** `audio/playback.py`, `mixer.py`, `buffer.py`, `waveform.py`, video preview adapter, playback/mixer unit and integration tests.

**Exit gate G09:** Real stems can be played from one shared clock, seek/mute/solo/gain behavior is correct, no unbounded buffering, preview is synchronized within agreed tolerance and actual listening checks pass.

---

# Phase 10: Desktop UI and UX

**Objective:** Deliver a polished, accessible native desktop interface around the verified services.  
**Dependencies:** G08/G09.  
**Exit evidence:** All required primary workflows usable through the GUI; responsive layouts, state/error handling and GUI tests.

![Proposed StemCut desktop workspace, with project controls, video preview, three aligned waveforms and mixer](assets/desktop-workspace.png)

*Figure. Original planning wireframe, not a screenshot of an implemented application. Waveforms and media shown are illustrative.*

![Proposed welcome, processing and export screens](assets/screen-flow.png)

*Figure. Planning wireframes for the main workflow. Controls and status text are conceptual.*

## 10.1 Design system and application shell

### Task SC-10.01 — Define visual and interaction system
- [ ] SC-10.01.1 Create light/dark tokens for backgrounds, surfaces, borders, text, focus and semantic status; dialogue/music/effects use colors plus explicit labels/icons.
- [ ] SC-10.01.2 Establish typography, spacing, icon size, button/input states, keyboard focus, error and loading patterns; preserve consistent readable contrast.
- [ ] SC-10.01.3 Define layout for 1280×720 minimum target and 1080p/1440p/HiDPI: responsive splitters, collapsible mixer/sidebar, horizontal timeline scrolling and no fixed desktop-size canvas.
- [ ] SC-10.01.4 Define shortcut map (space play/pause, Ctrl/Cmd+O import/open, Ctrl/Cmd+S save, Ctrl/Cmd+E export) with focus-aware behavior and platform differences.

### Task SC-10.02 — Main application shell
- [ ] SC-10.02.1 Implement Qt main window with menu bar, navigation/project area, central workspace, contextual panels and status bar.
- [ ] SC-10.02.2 Implement service injection, view-model state/event subscription, queued signals and main-thread-safe UI updates; no direct blocking model calls in widgets.
- [ ] SC-10.02.3 Persist window geometry, panel sizes and theme; recover gracefully when monitors/resolution change.
- [ ] SC-10.02.4 Implement accessibility names, tab order, keyboard navigation, readable status announcements and clear disabled control reasons.

## 10.2 Welcome, import and processing screens

### Task SC-10.03 — Welcome and project entry
- [ ] SC-10.03.1 Show create/open project, recent projects, drag-drop area and model availability status.
- [ ] SC-10.03.2 Connect file chooser/drop event to media inspection; validate paths and gracefully handle empty/multiple file selection.
- [ ] SC-10.03.3 Provide first-run model import/provisioning wizard with exact model size, license, verification and offline instructions.
- [ ] SC-10.03.4 Handle unavailable model, missing FFmpeg, unsupported device, permission errors and empty recent project list with actionable next steps.

### Task SC-10.04 — Import and separation setup
- [ ] SC-10.04.1 Display filename, duration, format, audio streams, rate, channels, source offset and estimated disk use.
- [ ] SC-10.04.2 Let user choose stream, approved model, CPU/GPU mode, optional validated quality preset, output project folder and explicit downmix behavior.
- [ ] SC-10.04.3 Disable processing on invalid configuration; explain why and preserve user choices when correcting inputs.
- [ ] SC-10.04.4 Start job through shared service; never duplicate decode/model code in the UI.

### Task SC-10.05 — Processing progress
- [ ] SC-10.05.1 Display distinct stages: validation, decoding, separation, reconstruction, finalization, completed.
- [ ] SC-10.05.2 Show actual processed duration/chunks, elapsed time and calibrated ETA or indeterminate state where unknown; do not invent smooth percent progress.
- [ ] SC-10.05.3 Provide cancel and retry, clear confirmation during final commit, concise error summary with optional diagnostic details.
- [ ] SC-10.05.4 Keep processing in controlled worker processes/threads; throttle progress events, disable conflicting actions and ensure GUI remains responsive.

## 10.3 Main editing workspace

### Task SC-10.06 — Timeline and waveform view
- [ ] SC-10.06.1 Show original stereo mix and three aligned labeled stem tracks with common time ruler and sample-clock playhead.
- [ ] SC-10.06.2 Implement zoom, scroll, fit, seek, selection and loop region via shared transport; show loading placeholder only while actual waveform cache builds.
- [ ] SC-10.06.3 Bind waveform views to verified project output files; never show simulated waveforms as processed audio.
- [ ] SC-10.06.4 Ensure track labels, axes and control hit targets remain usable when panel width is reduced or high-DPI scaling enabled.

### Task SC-10.07 — Mixer and transport controls
- [ ] SC-10.07.1 Connect play/pause/stop, seek, loop, original/reconstruction, gain, mute, solo and reset controls to playback engine.
- [ ] SC-10.07.2 Provide presets dialogue-only, no music, music-and-effects and custom; preserve/restore mixer settings and clearly mark active preset.
- [ ] SC-10.07.3 Render real peak meters, current time/total duration, selected playback device and clipping/underrun indicators.
- [ ] SC-10.07.4 Integrate synchronized video preview with resize/fullscreen capability where supported and clear fallback for unsupported codecs.

## 10.4 Export, settings and workflow completion

### Task SC-10.08 — Export and settings dialogs
- [ ] SC-10.08.1 Build export options for all stems/individual/custom mix/M&E/video, codec, rate/bit depth, output names/folder and conflict confirmation; connect Phase 12 adapters when available.
- [ ] SC-10.08.2 Show estimated output sizes, sample alignment and any lossy/normalization choices. Warn when export mode unsupported instead of silently substituting.
- [ ] SC-10.08.3 Build settings for model registry, audio device, CPU threads, concurrency, cache location/size, theme and local diagnostic controls.
- [ ] SC-10.08.4 Add About, installed versions, license notices, model provenance, help and local diagnostics export; no required account or analytics.

### Task SC-10.09 — GUI integration and accessibility tests
- [ ] SC-10.09.1 Automate welcome/import/progress/cancel/preview/export screen behavior using pytest-qt and deterministic service fixtures.
- [ ] SC-10.09.2 Run real-model GUI smoke with actual media; confirm displayed waveforms derive from output and transport works.
- [ ] SC-10.09.3 Test 1280×720, 1920×1080, 2560×1440, 150%/200% DPI, maximized/resized windows and both themes; check clipping, scrolling and focus.
- [ ] SC-10.09.4 Validate keyboard-only operation, contrast, accessible labels and platform-native dialogs; conduct real-device visual review before approval.

**Deliverables:** Design tokens, main shell, welcome/import/settings/workspace/progress/export screens, UI view models, GUI tests and actual screenshots only after implementation.

**Exit gate G10:** Primary import → real separation → interactive playback/mixing → basic export workflow is usable without CLI; responsive and accessible controls; no long inference freezes. Advanced batch, persistence and video export are not marked done until subsequent gates.

---

# Phase 11: Persistence and batch processing

**Objective:** Support durable projects, long-running queues, recovery and safe cache management.  
**Dependencies:** G08/G10 (storage components may start earlier).  
**Exit evidence:** Versioned manifests and DB migrations, crash/restart tests, complete batch workflow and ownership-aware cache cleanup.

## 11.1 Project data model

### Task SC-11.01 — Versioned project manifest
- [ ] SC-11.01.1 Define `.stemcut` JSON with schema version, project UUID/name, source identity/relative path or external reference, audio stream mapping, source fingerprint, sample counts/timebase, stem assets and checksums.
- [ ] SC-11.01.2 Store model ID/version/hash and inference config, mixer settings, waveform-cache references, created/modified dates and exports; do not store user secrets.
- [ ] SC-11.01.3 Implement atomic manifest writes, validation, backward migration and explicit rejection of unsupported future schema; preserve backup before migration.
- [ ] SC-11.01.4 Reopen projects with moved/missing source, verify linked files by identity/hash as appropriate, allow explicit relink and never delete external source files.

### Task SC-11.02 — SQLite metadata index
- [ ] SC-11.02.1 Implement schema and migrations with foreign keys and indexes; enable suitable journal mode and connection/thread policy.
- [ ] SC-11.02.2 Store metadata only, not media BLOBs; use parameterized queries, transactions and durable job attempts.
- [ ] SC-11.02.3 Designate project manifest/files as portable project truth and SQLite as app index/job ledger; define crash reconciliation when they diverge.
- [ ] SC-11.02.4 Test migrations, restart, duplicate IDs, transaction rollback, corrupted DB recovery and manifest reindexing; document backup strategy.

| Table | Key fields and relations (proposed) |
|---|---|
| `projects` | id, manifest_path, display_name, schema_version, created_at, updated_at |
| `media_assets` | id, project_id, source_ref, fingerprint, stream_index, audio_spec, start_pts |
| `separation_jobs` | id, project_id, attempt, model_hash, config_json, state, progress, error_code, timestamps |
| `stems` | id, job_id, stem_type, path, hash, sample_rate, samples, channels |
| `mixer_settings` | project_id, gains, mutes, solos, master_gain, updated_at |
| `exports` | id, project_id, mode, destination, state, settings, created_at |
| `models` | model_id, version, hash, path, status, manifest_version |
| `settings` | key, validated_value, version |

Unique constraints: canonical stem type per completed job; model ID/version/hash identity; valid state transitions. Avoid retaining sensitive absolute paths in optional diagnostic reports.

## 11.2 Durable job queue

### Task SC-11.03 — Job lifecycle and scheduler
- [ ] SC-11.03.1 Implement explicit state machine with guarded transitions, per-attempt ID, monotonically increasing progress sequence and terminal result record.
- [ ] SC-11.03.2 Implement queue ordering, pause/start-new-job control, configurable bounded concurrency, memory/CPU budget and disk preflight before each job.
- [ ] SC-11.03.3 Isolate workers, propagate cancellation token, handle timeouts and terminate FFmpeg/worker subprocess trees safely.
- [ ] SC-11.03.4 Classify retryable transient I/O/device errors versus permanent unsupported media/model issues; no uncontrolled automatic retries.

### Task SC-11.04 — Restart and crash recovery
- [ ] SC-11.04.1 On startup inspect active jobs and staging markers, verify process identity if relevant, mark interrupted jobs without pretending they completed.
- [ ] SC-11.04.2 Resume from verified durable checkpoints only when model, input fingerprint and config match; otherwise restart in a new attempt.
- [ ] SC-11.04.3 Reconcile file commits and DB state after interrupted atomic publication; use manifest/hash evidence before marking completed.
- [ ] SC-11.04.4 Simulate crashes during decode, inference, reconstruct and commit; ensure old complete results preserved and no orphaned active job blocks queue.

## 11.3 Batch UI and project/cache management

### Task SC-11.05 — Batch processing UX
- [ ] SC-11.05.1 Support multi-file/folder import with explicit traversal rules, filtering, symlink avoidance, duplicate detection and per-item stream configuration.
- [ ] SC-11.05.2 Show queue order, per-file duration, state, progress, cancel/retry, errors and aggregate counts; allow stop-on-error or continue behavior.
- [ ] SC-11.05.3 Apply export/output naming policy to avoid collisions; never automatically overwrite different source projects with same basename.
- [ ] SC-11.05.4 Test mixed valid/invalid batch, cancellation of one/all jobs, restart and constrained resources with real inference smoke.

### Task SC-11.06 — Cache and project lifecycle
- [ ] SC-11.06.1 Track managed cache/staging assets separately from user-owned source/export paths; use ownership marker and canonical path containment.
- [ ] SC-11.06.2 Implement size accounting, LRU/retention policy for regenerable artifacts, skip active/pinned assets and require confirmation for destructive project removal.
- [ ] SC-11.06.3 Provide open/save/save-as/recent projects, project migration, source relink, optional portable project copy and explicit export retention.
- [ ] SC-11.06.4 Test read-only projects, lost disk, symlink escape, low storage, deletion and recovery; ensure original user media never removed by cleanup.

**Deliverables:** Project manager, manifest schema/migrations, SQLite storage, scheduler, queue UI, cache management, recovery tests.

**Exit gate G11:** Projects survive restart and can be relinked; jobs are durable and cancellation/retry safe; batch queues work with arbitrary valid and invalid media; recovery preserves previous completed results and source ownership boundaries.

---

# Phase 12: Audio, video and timeline export

**Objective:** Produce reliable editable output files and validated integrations without losing timeline alignment.  
**Dependencies:** G07/G09/G11.  
**Exit evidence:** Audio export matrix, actual video remux/transcode tests, timestamp evidence and importer verification where claimed.

## 12.1 Audio stem and mix export

### Task SC-12.01 — Export contract and validation
- [ ] SC-12.01.1 Define export mode: all stems, individual stem, remove music, remove dialogue/M&E, custom mixer snapshot, or video replacement/additional track.
- [ ] SC-12.01.2 Validate all selected stem assets match expected rate, channels and length; validate codec/bit depth/rate and output folder policy.
- [ ] SC-12.01.3 Compute output names using sanitized project/stem variables; handle duplicates and conflict decisions explicitly; keep source untouched.
- [ ] SC-12.01.4 Estimate disk usage including temp outputs and codec overhead; require explicit overwrite where destination exists.

### Task SC-12.02 — Lossless and optional lossy outputs
- [ ] SC-12.02.1 Implement streaming WAV PCM16/24/float32 and FLAC via suitable approved library/FFmpeg; validate codec-specific limitations and maximum file sizes.
- [ ] SC-12.02.2 Implement common sample-rate conversion and deterministic sample counts; use suitable dither when reducing bit depth if enabled/documented.
- [ ] SC-12.02.3 Implement explicit peak normalization/loudness normalization for exported mix only as selected; detect clipping/overrange and warn or apply chosen prevention policy. Do not silently alter separate stems.
- [ ] SC-12.02.4 Support MP3 only when build and rights permit; document encoder priming/delay and recommend WAV/FLAC for sample-aligned editing.

### Task SC-12.03 — Export evidence and transactional writes
- [ ] SC-12.03.1 Use mixer state snapshot to compute streamed custom mix and presets with same gain semantics as preview.
- [ ] SC-12.03.2 Write to owned temporary path, independently probe/decode finished audio, verify sample rate/channels/duration and no unexpected clipping.
- [ ] SC-12.03.3 Atomically publish with conflict policy, record export manifest, checksums, codec parameters, input model and timing; cancellation leaves previous export intact.
- [ ] SC-12.03.4 Test mixed gain, absent stems, low disk, huge output, filename collisions, interruption and source hash preservation.

## 12.2 Video export

### Task SC-12.04 — Timestamp and stream mapping
- [ ] SC-12.04.1 Preserve selected video stream, original stream ordering/disposition as relevant and requested audio replacement/additional track; do not inadvertently replace every language track.
- [ ] SC-12.04.2 Map separated audio start and length to source timeline; handle negative/nonzero PTS, stream offsets, VFR and encoder delay according to explicit policy.
- [ ] SC-12.04.3 Define output handling for audio shorter/longer than video: preserve picture duration and align/pad/truncate audio only with documented user-visible policy.
- [ ] SC-12.04.4 Preserve compatible requested metadata, subtitles/chapters/other audio tracks where supported; warn about omitted tracks/container limitations before export.

### Task SC-12.05 — Remux and controlled transcode
- [ ] SC-12.05.1 Select compatible container/video codec; prefer stream-copy video and encode only chosen audio when supported.
- [ ] SC-12.05.2 If incompatible, explain container alternative or ask user to authorize explicit video transcode; expose quality preset and actual cost/expected change.
- [ ] SC-12.05.3 Track FFmpeg progress, cancellation, bounded stderr and resource limits; never execute arbitrary shell commands.
- [ ] SC-12.05.4 Independently probe output for intended streams, offsets/duration and decode validity; compare video stream payload/checksum when claiming unchanged stream copy, and validate A/V sync using fixtures.

## 12.3 Professional editing integration

### Task SC-12.06 — Universal aligned-stems package
- [ ] SC-12.06.1 Export all three synchronized WAVs plus manifest/README containing rate, start offset, sample length and source timecode where available.
- [ ] SC-12.06.2 Verify import/reconstruction in at least one actual editor on representative media; preserve stereo channel layout and avoid accidental timeline shifts.
- [ ] SC-12.06.3 Document editor-specific manual import steps as reliable fallback for unsupported XML integration.

### Task SC-12.07 — Conditional NLE timeline adapters
- [ ] SC-12.07.1 Determine actual supported interchange format/version for each intended editor (Resolve, Premiere, Final Cut); do not assume XML interchange compatibility.
- [ ] SC-12.07.2 Implement adapter with frame-rate rational/timebase mapping, media links, aligned clip starts/durations and separate labeled stereo tracks.
- [ ] SC-12.07.3 Validate generated files against format rules and actual importer versions; test NTSC fractional rates, nonzero audio offsets and moved media.
- [ ] SC-12.07.4 If an importer is unavailable or fails, keep integration marked experimental/deferred and retain universal WAV workflow. Do not claim untested application support.

**Deliverables:** Audio/mix/video exporter, settings and export job UI, aligned-stem package, tested timeline adapters only where validated, export regression suite.

**Exit gate G12:** All required lossless audio and video output modes pass independent decoding and timing checks; input media unchanged; clipping policy explicit; editor import compatibility only claimed for tested formats/versions.

---
# Phase 13: Security, privacy and resilience

**Objective:** Harden the entire application and artifact supply chain against malicious media, untrusted models, local data loss and resource exhaustion.  
**Dependencies:** Security controls are introduced in all earlier phases; G12 for final system hardening.  
**Exit evidence:** Threat model, SBOM, security test results, dependency review, documented release-blocking findings resolved.

## 13.1 Threat model and trust boundaries

### Task SC-13.01 — Enumerate assets and threat scenarios
- [ ] SC-13.01.1 Identify user source media, private projects, cache, checkpoints, app binaries, manifests, logs and release credentials; classify trust boundaries.
- [ ] SC-13.01.2 Model malicious media headers/codecs, path injection, unsafe archive extraction, hostile model graphs, untrusted project files, dependency compromise and disk/RAM exhaustion.
- [ ] SC-13.01.3 Define adversary assumptions, OS permissions, mitigations, residual risks and tests mapped to threats; do not claim complete sandboxing where unavailable.
- [ ] SC-13.01.4 Review design and implementation against threat inventory; prioritize exploitable paths and release blockers.

### Task SC-13.02 — Secure local subprocess and media boundaries
- [ ] SC-13.02.1 Verify patched FFmpeg/FFprobe binaries and selected codecs; resolve trusted executable paths rather than arbitrary current-directory binaries.
- [ ] SC-13.02.2 Enforce shell-free argument arrays, explicit local protocol whitelist, no remote playlists/URLs, and no unrestricted user-supplied flags.
- [ ] SC-13.02.3 Apply practical process-tree timeouts, file/byte/duration limits, constrained worker privileges and platform-supported resource restrictions.
- [ ] SC-13.02.4 Test malicious filenames, malformed/truncated media, oversized metadata, recursive inputs and cancellation while stderr is busy; verify no external network access.

## 13.2 Model and filesystem integrity

### Task SC-13.03 — Secure model installation/loading
- [ ] SC-13.03.1 Use trusted signed release manifest and hashes, validated model ID/version and size bounds; do not treat hash alone as proof of origin.
- [ ] SC-13.03.2 Reject arbitrary Python model code, untrusted pickle checkpoints, unexpected custom ops and external tensor references escaping the model directory.
- [ ] SC-13.03.3 Run controlled model validation before activation; handle malformed ONNX, unsupported shape and resource abuse without replacing approved model.
- [ ] SC-13.03.4 Support safe rollback, explicit revocation notices and locally imported trusted bundles; no silent network calls to activate offline inference.

### Task SC-13.04 — Filesystem and database safety
- [ ] SC-13.04.1 Validate canonical paths, symlink boundaries, reserved names, archive member paths and output collision rules across operating systems.
- [ ] SC-13.04.2 Use private app-owned staging directories, atomic writes, safe file permissions and ownership markers for cleanup.
- [ ] SC-13.04.3 Verify source media hashes before/after destructive operations and never delete source during project/cache cleanup.
- [ ] SC-13.04.4 Parameterize SQL, validate manifest schema and test corrupt DB, path traversal, symlink escape, unsafe extraction and concurrent writes.

## 13.3 Privacy and failure resilience

### Task SC-13.05 — Privacy-by-default review
- [ ] SC-13.05.1 Disable telemetry and remote media/model requests by default; make optional model/update requests separate, explicit and transparent.
- [ ] SC-13.05.2 Audit network behavior with monitoring/firewall during offline install/provisioned processing, preview and export.
- [ ] SC-13.05.3 Redact logs, avoid source audio samples in diagnostics, make sharing user-initiated and show contents before exporting reports.
- [ ] SC-13.05.4 Document local storage paths, cache retention, deletion controls, no-account operation and limits of OS-level privacy.

### Task SC-13.06 — Resource and recovery review
- [ ] SC-13.06.1 Enforce worker, RAM, disk, decoded sample and archive size bounds; handle user-configurable caps without unbounded overrides.
- [ ] SC-13.06.2 Test out-of-disk, process kill, worker crash, unplugged audio device, missing media, invalid model, power-loss-style interruption and restart.
- [ ] SC-13.06.3 Ensure meaningful error codes, safe retry, cleanup and retained completed assets; no stuck jobs, orphan processes or false completion.

## 13.4 Supply chain and disclosure

### Task SC-13.07 — Audit dependencies and release pipeline
- [ ] SC-13.07.1 Generate SBOM for source, packaged runtime, native binaries and model artifacts; record exact versions, hashes and licenses.
- [ ] SC-13.07.2 Run dependency/advisory scans (including native media tools), secret scans and relevant static security checks; triage actual exposure and severity.
- [ ] SC-13.07.3 Restrict CI permissions, isolate signing credentials and protect release jobs; pin trusted actions and review changes to dependencies.
- [ ] SC-13.07.4 Create `SECURITY.md`, reporting channel, supported-version and patch policy; define security release workflow and rollback procedures.

**Deliverables:** `docs/threat-model.md`, security controls, SBOM, vulnerability triage, privacy statement, resource/failure test results and security policy.

**Exit gate G13:** No unresolved release-blocking security findings, no unauthorized network/media transfer, controlled resource use, safe file ownership and reviewed distribution dependencies. Document accepted residual risks and obtain explicit approval for any exception.

---

# Phase 14: System testing and acceptance

**Objective:** Validate generalized behavior with real model inference, representative media and failure scenarios on actual target platforms.  
**Dependencies:** G08–G13.  
**Exit evidence:** Traceable requirements matrix, test logs, actual benchmark reports, manual QA, defect triage and release candidate approval.

## 14.1 Automated coverage

### Task SC-14.01 — Build deterministic unit and property tests
- [ ] SC-14.01.1 Cover transforms, chunk math, resampling, mixer gains, output naming, manifests, validation and state transitions.
- [ ] SC-14.01.2 Use Hypothesis/randomized tests for lengths, rates, amplitudes, overlap settings, path names and valid/invalid job sequences; store seed on failure.
- [ ] SC-14.01.3 Test all boundary cases: one sample, shorter than FFT/chunk, exact chunk multiples, silence, NaN/Inf, absent source, long length.
- [ ] SC-14.01.4 Target ≥85% deterministic core coverage as proposed; inspect uncovered critical branches instead of relying on coverage percentage alone.

### Task SC-14.02 — Real integration suite
- [ ] SC-14.02.1 Decode genuine generated/rights-cleared WAV/video fixtures using distributed FFmpeg; use actual approved ONNX model for integration subset.
- [ ] SC-14.02.2 Run import → separate → validate → mix → audio export → video export; independently decode output and compare timing and numerical contracts.
- [ ] SC-14.02.3 Test model load/parity, invalid artifact, missing providers, resource limits and interruption with real workers.
- [ ] SC-14.02.4 Run offline tests with network blocked and model provisioned; ensure no external services required.

## 14.2 Media and platform matrix

| Dimension | Test coverage |
|---|---|
| Duration | Sub-second, 10 s, 10 min, 1 h, 3 h, WAV >4 GiB boundary where applicable |
| Rate | 16, 22.05, 44.1, 48, 96 kHz inputs and supported export choices |
| Channels | Mono, stereo, supported downmix and rejected unsupported layout |
| Signal | Silence, quiet, clipped source, impulses, phase asymmetry, missing stems |
| Content | Speech, instrumental/vocal music, crowd, action, effects, overlaps |
| Codec/container | All advertised imports/exports; unsupported/encrypted/corrupt/truncated cases |
| Video | Multiple audio streams, VFR, nonzero/negative PTS, NTSC rates, audio offsets |
| Path | Unicode, spaces, reserved names, long paths, collision, symlink, permissions |
| System | Low disk, worker crash, cancelled job, missing output, DB corruption, offline |
| Display | 1280×720, 1080p, 1440p, HiDPI, maximized/resized, light/dark |
| Hardware | Reference minimum and recommended CPUs, optional supported GPU and Apple Silicon |
| OS | Linux x64, Windows x64, macOS Apple Silicon; Intel Mac only if actually tested |

### Task SC-14.03 — Execute matrix and report capabilities
- [ ] SC-14.03.1 Generate synthetic fixtures with known stereo time offsets and known exact lengths; include rights-cleared real audio for listening and quality metrics.
- [ ] SC-14.03.2 Run deterministic fast matrix in CI; schedule long-file/quality/platform jobs separately so resource-heavy tests are never silently skipped.
- [ ] SC-14.03.3 Maintain per-format/platform support table with tested versions and known limitations; remove untested claims from release docs.
- [ ] SC-14.03.4 Test actual installation package on clean target machines, not just development environment; Phase 15 repeats clean-install validation.

## 14.3 GUI, usability and performance

### Task SC-14.04 — UI acceptance
- [ ] SC-14.04.1 Automate primary GUI paths, error and empty states, keyboard shortcuts, gain/mute/solo, seek, export and project reopening.
- [ ] SC-14.04.2 Verify screen resize/maximize, high DPI, text truncation, splitters, dark/light themes and focus behavior on real platforms.
- [ ] SC-14.04.3 Measure responsiveness during separation/batch, playback underruns and A/V drift; investigate actual bottlenecks.
- [ ] SC-14.04.4 Have an editor perform import → no music → M&E → video export without developer guidance; record friction and corrective tasks.

### Task SC-14.05 — Benchmark release candidate
- [ ] SC-14.05.1 Re-run fixed held-out quality benchmark on exact shipped model/backend and hardware; publish per-stem metrics and actual listening results.
- [ ] SC-14.05.2 Measure end-to-end throughput, inference RTF, peak process-tree RAM, disk growth, startup and cancellation on declared reference systems.
- [ ] SC-14.05.3 Compare with previous accepted artifact and target thresholds; detect performance/stereo regression and evaluate quantization separately.
- [ ] SC-14.05.4 Save raw measurement reports, model/data/commit hashes and environment; no fabricated benchmark values or hand-edited pass statuses.

## 14.4 Defect triage and acceptance

### Task SC-14.06 — Final test governance
- [ ] SC-14.06.1 Map US-01–15 to phase task IDs, automated tests, manual test evidence and release status.
- [ ] SC-14.06.2 Classify defects as release-blocking, high, medium or minor with impact and reproduction; fix underlying generalized failure, not just fixture behavior.
- [ ] SC-14.06.3 Re-run affected test groups and full relevant regression suite after fixes; do not remove or loosen tests to get green CI.
- [ ] SC-14.06.4 Record approved conditional deferrals (e.g. specific NLE adapter), known limitations and release candidate review; fail on missing mandatory evidence.

**Deliverables:** Automated suite, fixtures/license manifest, requirements-to-tests matrix, OS/codec capability report, performance/quality evidence, accessibility review and defect log.

**Exit gate G14:** Every required feature has verified evidence; no open release blockers; release-quality model meets frozen criteria or release remains blocked. Conditional features only advertised if tested.

---

# Phase 15: Packaging and distribution

**Objective:** Build safe, installable application packages that run without manual Python installation.  
**Dependencies:** G13/G14 and model redistribution approval or lawful explicit provisioning workflow.  
**Exit evidence:** Reproducible package recipe, signed/checksummed artifacts, clean-machine installation/uninstall/offline tests, platform-specific release notes.

![Release pipeline from source and model validation through platform builds and clean-machine acceptance](assets/release-pipeline.png)

## 15.1 Runtime bundle

### Task SC-15.01 — Assemble production dependencies
- [ ] SC-15.01.1 Freeze runtime-only dependency graph (no training PyTorch/CUDA unless explicitly required for separate optional package); select tested Python interpreter and native wheels.
- [ ] SC-15.01.2 Build PyInstaller one-folder package with Qt plugins, ONNX Runtime, sound libraries and verified FFmpeg/FFprobe binaries; resolve native library discovery per OS.
- [ ] SC-15.01.3 Include approved model artifact or explicit offline-capable trusted import flow; validate manifest and model compatibility at first run.
- [ ] SC-15.01.4 Include icons, application metadata, license texts, third-party notices, SBOM, help and support paths; verify package content matches declared build.

### Task SC-15.02 — Minimize and validate bundle
- [ ] SC-15.02.1 Remove unused Qt plugins, unnecessary training dependencies, caches, private paths and test assets; preserve all required codec/audio functionality.
- [ ] SC-15.02.2 Measure package size, install size, cold/warm startup and dependency loading on clean OS; record actual numbers rather than promised package size.
- [ ] SC-15.02.3 Confirm local working directories, readonly application bundle, portable project paths and non-admin default install where possible.

## 15.2 Platform installers

### Task SC-15.03 — Windows x64
- [ ] SC-15.03.1 Build Windows x64 runtime on Windows runner; package signed installer or documented unsigned test package plus portable distribution if supported.
- [ ] SC-15.03.2 Register shortcuts/file associations only with appropriate installer behavior; preserve user projects and settings during upgrade/uninstall.
- [ ] SC-15.03.3 Test clean Windows machine without developer tools, audio devices, Unicode/long paths and real model inference; document signing/SmartScreen status.

### Task SC-15.04 — Linux x64
- [ ] SC-15.04.1 Build against declared compatible distro/glibc baseline; package AppImage or validated equivalent portable bundle.
- [ ] SC-15.04.2 Test distribution dependencies, Wayland/X11 where supported, PulseAudio/PipeWire/ALSA through actual device layer and FFmpeg binary compatibility.
- [ ] SC-15.04.3 Test clean supported distro, no system Python dependency, offline workflow and upgrade/uninstall instructions; document exact tested distros.

### Task SC-15.05 — macOS Apple Silicon
- [ ] SC-15.05.1 Build arm64 `.app` and `.dmg` on appropriate runner; verify native architecture for Python, Qt, ONNX and media tools.
- [ ] SC-15.05.2 Handle application permissions, bundle paths, model cache and audio output; evaluate signing/notarization requirements and costs before public distribution.
- [ ] SC-15.05.3 Test clean supported macOS on actual Apple Silicon; document Gatekeeper status; do not claim Intel Mac compatibility without separate build and test.

## 15.3 Release automation and verification

### Task SC-15.06 — CI/CD release workflows
- [ ] SC-15.06.1 Define `ci.yml`, `integration.yml`, `model-validation.yml`, `benchmark.yml`, `security.yml`, `desktop-build.yml`, `release.yml` with least-privilege permissions.
- [ ] SC-15.06.2 Build per-OS packages from exact tag/commit and approved model hash; sign artifacts where available, generate checksum manifest and SBOM.
- [ ] SC-15.06.3 Require successful tests and human release approval before publishing; prevent untrusted PR code from reaching release credentials.
- [ ] SC-15.06.4 Publish versioned artifacts to approved GitHub Releases or distribution channel, with provenance, install instructions, known issues and rollback path.

### Task SC-15.07 — Clean-install acceptance
- [ ] SC-15.07.1 Verify installer checksum/signature, install on clean VM/hardware and launch without developer dependencies.
- [ ] SC-15.07.2 Install/import approved model, disable network and run actual audio/video separation, playback, export, reopen and batch smoke.
- [ ] SC-15.07.3 Test update from prior version, project migration and uninstall; ensure user source media and exports survive.
- [ ] SC-15.07.4 Record package hashes, OS, installer/runtime/model versions, logs and evidence; block publication for platform-specific failures.

**Deliverables:** Platform package recipes, installer artifacts, checksum/signature manifest, SBOM/notices, release workflows, clean-install report and support documentation.

**Exit gate G15:** At least the declared release platforms pass actual installed-app workflow offline. Unsupported platforms are clearly excluded from release claims. Rights and security gates must pass; unsigned builds are labeled experimental where appropriate.

---

# Phase 16: Alpha, beta and release

**Objective:** Validate real editing workflows with independent users and release only after evidence supports all advertised capabilities.  
**Dependencies:** G14/G15; public distribution rights resolved.  
**Exit evidence:** Feedback and fix log, approved release decision, versioned public artifacts and honest measured product documentation.

## 16.1 Alpha validation

### Task SC-16.01 — Controlled technical alpha
- [ ] SC-16.01.1 Select a small group of authorized technical testers across supported OS/CPU classes; explain concept-to-alpha limitations and privacy behavior.
- [ ] SC-16.01.2 Provide rights-cleared sample projects and instructions: import, split, no music, dialogue only, M&E, save/reopen, export.
- [ ] SC-16.01.3 Collect voluntary issue reports and sanitized diagnostics only with consent; do not request private media by default.
- [ ] SC-16.01.4 Triage crashes, separation errors, performance, synchronization, UI and installation issues; fix and rerun relevant gates.

## 16.2 Editor beta

### Task SC-16.02 — Real-world workflow tests
- [ ] SC-16.02.1 Invite video editors/localization professionals to evaluate dialogue clarity, bleed, preservation of effects, M&E quality and export usefulness.
- [ ] SC-16.02.2 Measure task completion, actual processing time, failures, quality scores and friction using explicit test protocol; do not convert anecdotal feedback into invented statistics.
- [ ] SC-16.02.3 Capture difficult scenes only with explicit rights/permission; add generalizable anonymized regression fixtures when lawful.
- [ ] SC-16.02.4 Prioritize release-blocking findings and retest; if quality target fails, return to Phases 02–06 rather than adding UI features to conceal it.

## 16.3 Release decision and communication

### Task SC-16.03 — Final v1.0 acceptance
- [ ] SC-16.03.1 Confirm all mandatory gates G00–G15, model rights, supported platforms, current vulnerability review and final release package hashes.
- [ ] SC-16.03.2 Verify quality/performance thresholds, per-stem reports, actual supported codecs, documented known limitations and beta findings resolved or approved.
- [ ] SC-16.03.3 Tag exact release commit and publish approved binaries, model assets/provisioning, checksums, release notes, license notices and user guide.
- [ ] SC-16.03.4 Provide rollback/download of supported previous release, issue reporting and troubleshooting; define patch cadence and model-update policy.

### Task SC-16.04 — Portfolio and product documentation
- [ ] SC-16.04.1 Update public case study status only after actual implementation; replace concept mockups with genuine screenshots while keeping illustrative diagrams labeled.
- [ ] SC-16.04.2 Publish actual before/after examples using redistributable media and measured model output; clearly separate source-paper numbers from StemCut results.
- [ ] SC-16.04.3 Add user guide, architecture, supported platforms, model provenance and benchmark methodology; avoid unsupported claims such as perfect separation, universal CPU speed or no maintenance.
- [ ] SC-16.04.4 Add project/release link only once verified and authorized; do not expose internal market/feasibility reports in public case study.

## 16.4 Maintenance and expansion

### Task SC-16.05 — Establish maintenance process
- [ ] SC-16.05.1 Monitor security advisories, OS/runtime compatibility and release feedback; review exact shipped dependency versions rather than relying on major version only.
- [ ] SC-16.05.2 Test and publish security/bugfix releases with reproducible changelog, artifact hashes and regression evidence.
- [ ] SC-16.05.3 Keep model improvements optional/versioned; preserve old projects' provenance and allow explicit reprocessing.
- [ ] SC-16.05.4 Prioritize post-v1 features based on actual user needs: higher-quality model, dialogue enhancement, vocal music handling, acceleration, VST3/CLAP, NLE plugins, surround and browser runtime. Do not expand v1 before its mandatory gates pass.

**Deliverables:** Alpha/beta evidence, issue triage, accepted quality and security report, v1.0 artifacts, documentation, portfolio update and maintenance plan.

**Exit gate G16:** A real installable offline product performs three-stem separation, synchronized audition, project management, batch and verified audio/video export on declared supported systems. No blocked mandatory task is marked complete; documented limitations are honest. Product quality is demonstrated by actual independent benchmark and user evidence.

---

# E. Release gates, targets and estimates

## E.1 Proposed numerical acceptance thresholds

These values are **targets from the previous roadmap, not achieved metrics or a verified replica of the research benchmark**. Freeze metric definitions, hardware and validation criteria during Phase 00. For metrics without an agreed threshold, set measurable values before the corresponding gate; do not silently approve unknown quality.

| Metric | Integration target | v1 release target |
|---|---|---|
| Average SI-SDR, fixed held-out benchmark | ≥6 dB | ≥9 dB with documented aggregation |
| SI-SDR improvement | Positive for each stem on aggregate | Positive per stem; agreed subgroup limits and listening quality |
| CPU inference RTF | ≤2.0 | ≤1.0 on reference consumer CPU |
| Peak process-tree RAM, long file | ≤4 GB | ≤2 GB target on declared reference workload |
| Export sample-count mismatch | 0 | 0 samples for lossless stem output |
| NaN/Inf | 0 | 0 |
| Unintended clipping | 0 | 0; explicit warning/handling for user-selected mix |
| Stereo ILD/ITD/ICC | Defined in frozen protocol | Pass predeclared limits and listening tests |
| A/V sync drift | Define explicit fixture tolerance | Within frozen tolerance; account for timebase/frame quantization |
| Playback underruns and seek | Measure on reference hardware | No sustained audible glitch in declared workload; test documented latency |
| Unit coverage of deterministic core | Grow incrementally | ≥85% target plus critical branch coverage |
| Security | No known blocker | No unresolved release-blocking issue |
| Offline | Provisioned local inference | Full required workflow with network disabled |

RTF = measured processing seconds / audio duration seconds. For a 30-minute clip at measured inference RTF 0.25, inference alone takes 7.5 minutes; decode, preprocessing, reconstruction and export add overhead. Never present this as a measured StemCut speed.

## E.2 Minimum and recommended hardware targets

| Component | Minimum proposed | Recommended proposed |
|---|---|---|
| CPU | Modern 64-bit quad-core | 6–8 cores or better |
| RAM | 8 GB | 16 GB |
| Disk | 5 GB baseline for app and small project, subject to measured install size | 20 GB+ and preflight based on file size/duration |
| GPU | Not required for inference | Optional supported accelerator |
| Network | Initial explicit provisioning only if needed | Offline during processing |
| Display | 1280×720 | 1920×1080 or higher |

Training requirements are separate and must be measured with the pilot. These minimums cannot be advertised until tested on actual machines.

### Disk-space estimate

`bytes_per_track = duration_seconds × sample_rate × channels × bytes_per_sample`

At 48 kHz stereo float32: one hour = 1,382,400,000 bytes ≈ 1.38 GB per track; original decoded PCM + three stems ≈ 5.53 GB per hour. Three hours ≈ 16.59 GB before original video, temporary buffers, cache or exports. Classic RIFF WAV size limits may be exceeded; select RF64 or supported alternative when needed. Preflight must account for actual retained files, stage buffers, available space and reserve. This is an estimate, not total application install size.

## E.3 Delivery milestones

| Milestone | Dependencies | Evidence |
|---|---|---|
| M0 — Research path approved | G00 | Rights/spec/model path and benchmark plan |
| M1 — Reproducible foundation | G01–G03 | Environment, dataset, trainable model or verified acquisition |
| M2 — Validated model | G04–G05 | Model artifact, real per-stem metrics and stereo quality |
| M3 — Optimized runtime | G06–G07 | ONNX parity, media engine, resource measurements |
| M4 — Working CLI | G08 | Real audio/video through actual inference and export |
| M5 — Desktop editing | G09–G10 | Real synchronized playback, mixer and primary GUI |
| M6 — Full application | G11–G12 | Durable projects, batch, export and tested adapters |
| M7 — Release candidate | G13–G15 | Security, quality, installed-app test evidence |
| M8 — Production v1.0 | G16 | Beta acceptance, approved artifacts, honest documentation |

Suggested version progression: v0.1 research/data → v0.2 model → v0.3 runtime → v0.4 CLI → v0.5 desktop → v0.6 projects/batch → v0.7 advanced exports → v0.8 hardened alpha → v0.9 public beta → v1.0 validated release. Version numbers are labels, not evidence of completion.

## E.4 Planning effort and budget

| Workstream | Person-days, lower | Person-days, upper |
|---|---:|---:|
| Research and licensing | 3 | 5 |
| Repository foundation | 2 | 4 |
| Dataset preparation | 5 | 10 |
| Model implementation | 5 | 12 |
| Training and iteration | 10 | 30 |
| Evaluation and optimization | 5 | 10 |
| Media engine and CLI | 6 | 10 |
| Playback and desktop UI | 8 | 15 |
| Projects, batch and export | 6 | 12 |
| Security and testing | 6 | 12 |
| Packaging and beta | 5 | 10 |
| **Total** | **61** | **130** |

The previous roadmap's estimates are retained as tentative full-time-equivalent engineering effort (488–1,040 hours at eight hours/day), excluding unattended training, author/licensing delays, equipment access, signing and repeated beta cycles. At 20 hours/week, approximately 25–52 weeks of engineering effort; at 40 hours/week, 13–26 weeks. These are not commitments, and training quality could require substantially more effort. Obtaining suitable verified weights could shorten the training path.

| Cost item | Approach |
|---|---|
| Application inference | User device; no required hosted inference |
| Development software | Free/open tools where license and capability permit |
| Data | Verify terms; account for download, local disk and upstream rights |
| Training | Pilot local/available GPU; obtain approval before paid compute |
| CI/build | Available GitHub runner quotas; check platform limits |
| Distribution | Approved release channel; storage/transfer constraints |
| Signing/notarization | Potential fees; confirm before release |
| Maintenance | Real developer time for patches, OS changes, user support and model updates |

No zero-cost training guarantee or zero-maintenance promise. A failed model-quality gate is a stop/rework decision, not a reason to bypass evaluation.

## E.5 Release acceptance checklist

- [ ] R01 — Source, dataset, model and redistribution rights verified or explicit lawful user provisioning documented.
- [ ] R02 — Actual validated checkpoint and artifact hashes available; model card includes architecture, training/provenance and limitations.
- [ ] R03 — Frozen held-out evaluation meets per-stem quality, stereo and listening criteria.
- [ ] R04 — CPU-first inference, resource bounds and actual reference hardware benchmarks passed.
- [ ] R05 — Valid real audio/video input and selected stream yield exactly three synchronized stereo stems; original files unchanged.
- [ ] R06 — Long-file processing, cancellation, restart and resource failure behavior verified.
- [ ] R07 — Shared-clock playback, timeline, gain, mute, solo, seeking and preview function with real output.
- [ ] R08 — GUI responds to window resizing and DPI; accessibility, error and loading states verified.
- [ ] R09 — Projects, migrations, batch, cache and relinking function reliably.
- [ ] R10 — Required lossless audio, mixes, M&E and video exports independently decoded and timing verified.
- [ ] R11 — Supported media formats and optional editor/GPU integrations have actual evidence; untested capabilities excluded.
- [ ] R12 — Offline mode verified without external requests after provisioning.
- [ ] R13 — Security findings triaged; no release blocker; SBOM, notices and update policy complete.
- [ ] R14 — Clean install, uninstall, upgrade and real workflow verified on every advertised OS.
- [ ] R15 — Beta feedback, known limitations and final owner release approval recorded.
- [ ] R16 — Public release and case study contain only truthful implementation and measured results.

---

# F. Development agent execution protocol

## F.1 Master implementation prompt

> Act as a senior applied ML engineer, audio DSP engineer, cross-platform desktop architect and application security engineer. Build StemCut Stereo using this specification as the source of truth. Implement phases 00–16 with task IDs and dependency gates. Produce real model inference, not placeholder separation, and prioritize a working CLI before the complete GUI. Keep modules dynamic, reusable and configurable for arbitrary supported media. Do not hardcode fixes for specific fixtures or claim untested results. Record uncertainty and blockers, follow security/licensing constraints, and do not bypass acceptance gates. Use a separate repository, locked environments, incremental tested commits and complete documentation. Do not publish, purchase resources or release third-party weights without the necessary authorization and rights.

### Required procedure per task

1. Inspect actual current repository and tracker; do not overwrite existing work blindly.
2. Resolve dependencies and identify exact task ID, inputs, outputs and relevant tests.
3. Design the smallest coherent implementation consistent with contracts; record any significant decision in an ADR.
4. Implement generalized behavior plus unit/integration/security tests where applicable.
5. Run actual checks in the available environment; distinguish pass/fail/not run/blocked.
6. Fix underlying failures; preserve test integrity. When environment prevents a test, report blocker and exact command for verification rather than marking complete.
7. Update docs and tracker with evidence; create coherent incremental commit if authorized.
8. Check phase exit gate. Continue only to dependent work when passed; independent scaffolding may proceed without false completion.

### Mandatory restrictions

- No dummy separation, fabricated metrics, mock inference in production, pre-separated samples labeled as AI output or unpublished claims.
- No silently substituted models, unstated training assumptions, unauthorized data/weights, unsafe untrusted checkpoint loading or fake benchmark parity.
- No cloud service requirement, hidden telemetry, external media upload, unnecessary framework/database, unsafe subprocesses or destructive source-file operations.
- No removing/weakening failing tests, hardcoded fixture names, hidden catches that report success, or blanket skipped tests to achieve green CI.
- No claims of commercial readiness without redistribution rights and model-quality validation.

## F.2 Reporting template

```markdown
## Phase XX — title
- Status: not_started | in_progress | blocked | implemented_unverified | verified
- Dependencies: task/gate IDs
- Task IDs completed:
- Task IDs remaining:
- Files created/modified:
- Architecture decisions and source references:
- Actual commands/tests executed:
- Results (pass/fail/not run; include log paths):
- Model/data/commit hashes if applicable:
- Security/privacy/licensing considerations:
- Known issues and blockers:
- Gate criteria and evidence:
- Next dependency-safe task:
```

## F.3 Initial implementation order

Start with SC-00.01–00.06 and SC-01.01–01.05. Once the model/data path is known, execute Phase 02 and the applicable model path, then real quality evaluation. Do not start full GUI development to hide a blocked AI engine. A UI wireframe is allowed for planning, not model evidence. If a legally distributable official checkpoint exists, record the alternative tasks completed and evidence rather than pretending a new model was trained.

---

# G. Sources and open decisions

## G.1 Existing research inputs

This specification expands the preceding StemCut end-to-end roadmap and the previously supplied product idea, independent audit and portfolio research text. It is not a new research investigation. The numbers from the paper and dataset/license descriptions are carried forward from that research as reported claims requiring confirmation at Phase 00. No new research session, source-repository change, model training or app implementation has been performed in producing this document.

| Reference | Use |
|---|---|
| [LiteCASS paper](https://arxiv.org/abs/2609.23453) | Verify actual model architecture, reported results and training specification |
| [Divide and Remaster v3](https://github.com/kwatcharasupat/divide-and-remaster-v3) | Source data, documentation and licensing |
| [DnR v3 validation/test release](https://zenodo.org/records/12658755) | Benchmark source; verify exact release and integrity |
| [BandIt v2](https://github.com/kwatcharasupat/bandit-v2) | Candidate reference implementation; independently verify license and stereo compatibility |
| [PyTorch ONNX export](https://docs.pytorch.org/docs/main/onnx_export.html) | Runtime conversion; check current supported API |
| [ONNX Runtime](https://onnxruntime.ai/docs/) | CPU execution, optimization and quantization |
| [FFmpeg](https://ffmpeg.org/documentation.html) | Media decode/export and timestamp behavior |
| [FFmpeg legal](https://ffmpeg.org/legal.html) | Distribution build configuration and license considerations |
| [Qt for Python](https://doc.qt.io/qtforpython-6/) | Desktop GUI/runtime |
| [StemCut concept case study](https://arunrathore.netlify.app/projects/stemcut-stereo/) | Public product concept; not release evidence |

## G.2 Decisions requiring evidence or owner approval

| Decision | Current state | Resolve at |
|---|---|---|
| Official LiteCASS weights/license | Not verified available in supplied research | Phase 00 |
| Architecture/training hyperparameters | Some details not verified | Phase 00/03 |
| Dataset/source and trained-weight redistribution rights | Review required | Phase 00/04/15 |
| Available GPU and total training cost | Unknown until measured pilot | Phase 04 |
| Exact reference consumer CPUs/quality thresholds | Proposed, not confirmed | Phase 00/05 |
| Native rate and chunking | Model-specific, not fixed by this plan | Phase 03/06 |
| Quantization and hardware accelerators | Conditional on measured quality | Phase 06 |
| Actual codec, installer and signing support | Verify per platform | Phase 12/15 |
| NLE-specific integration | Conditional on actual importer tests | Phase 12 |
| Source repository license and release channel | Owner decision | Phase 00/15 |

## G.3 Visual asset notes

The concept illustration is the existing StemCut portfolio asset. The architecture, data, playback, job and release diagrams and desktop wireframes are original planning visuals generated from this specification. They are not screenshots or evidence of implementation. Core Mermaid diagrams remain editable in Markdown; the packaged PNG diagrams and wireframes work offline. Keep `assets/` beside this Markdown file for all images to render.

**End of specification.**
