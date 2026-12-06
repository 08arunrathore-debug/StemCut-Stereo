# Benchmark protocol v0 — proposed, not frozen

G00 remains open until actual split fingerprints, licensed listening clips,
reference hardware and stereo thresholds are fixed. Do not tune on test data.

## Required measurements

- Evaluate at least 200 untouched scenes, preserving official source identities.
  Freeze source/split SHA-256 and rights manifest before training or tuning.
- Report dialogue/music/SFX separately. Compute zero-mean SI-SDR over flattened
  stereo channels with one common scale, in float64; SI-SDRi subtracts the
  mixture-to-target score. Declare epsilon and silent-target exclusions; report
  absent-source energy separately. Aggregate per-clip then per-stem, not by
  concatenating an entire dataset. Report counts and uncertainty.
- Measure windowed ILD, ITD and ICC against aligned reference stereo, with
  energy thresholds, window/hop, lag range and exclusions fixed before tuning.
  Numerical stereo acceptance thresholds are **unresolved**, not passed.
- Integration targets from the supplied plan: average SI-SDR >=6 dB and positive
  per-stem SI-SDRi, inference RTF <=2, process-tree RAM <=4 GB. Release targets:
  >=9 dB, RTF <=1, RAM <=2 GB on approved consumer hardware. These are targets.
- Lossless outputs: exactly matched sample counts, finite samples, three stereo
  stems; verify no unintended clipping and preserve original source SHA-256.
- Time decode, preprocess, inference, reconstruction and export separately;
  report end-to-end time and RTF. Include warm/cold runs, threads, power mode,
  OS, commit, model hash, input hash, CPU and process-tree peak RSS.
- Test variable durations, sample rates, mono conversion, asymmetric stereo,
  absent stems, silence, long recordings, cancellation, and malformed media.
- Test network-disabled operation after explicit provisioning. No user media
  upload. Real inference and licensed real reference audio required for quality.

## Available development machine

Intel Core i3-1115G4, 2 physical cores / 4 threads, x86_64 Linux, about 7.1 GiB
RAM, 281 GiB disk free at inspection. No NVIDIA device detected. Not an approved
minimum/reference benchmark pair. Power settings and recommended-class machine
are unrecorded. No training throughput, bandwidth or cost estimate measured.

No benchmark has been executed. Full training/large acquisition is deferred
until rights, resource requirements and pilot budget are resolved.
