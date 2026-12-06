# Benchmark protocol v1 — specified, not frozen

G00 remains open. The [candidate selection](phase00/candidate-test-selection.json)
contains 200 official test identities with CSV hashes, not verified clean reference
waveforms. Preserve official splits; resolve source identities, licenses and
cross-split duplicate hashes before any training or tuning. Independent real-world
listening material still needs lawful acquisition and attribution. Never select
clips based on model scores.

## Quality measurements

For each aligned clip/stem, use float64, subtract each channel's time mean, then
flatten stereo with one shared projection scale. With reference s and estimate x,
alpha = dot(x,s) / max(dot(s,s), 1e-12). SI-SDR =
10 log10(max(sum((alpha*s)^2),1e-12) / max(sum((x-alpha*s)^2),1e-12)).
Compute SI-SDRi by subtracting the mixture's score under the same procedure.
Exclude reference stems below -80 dBFS RMS, report their counts, and report their
estimated energy in dBFS separately. Zero estimates on active references must be
flagged as failures even if epsilon yields a finite score. Do not silently discard
failed clips. Aggregate per clip then per stem and macro-average stems; report
mean, median and seeded (seed 42) 10,000 clip-bootstrap 95% intervals.

Stereo diagnostics use 100 ms Hann windows and 50 ms hop on aligned 48 kHz audio.
Exclude windows whose reference channel RMS is below -60 dBFS in either channel;
report coverage. ILD is 20 log10(max(RMS_L,1e-12)/max(RMS_R,1e-12)); report
absolute error in dB. ITD is the lag maximizing normalized cross-correlation in
±48 samples; remove channel means, use overlap-normalized energy, break ties by
smallest absolute lag then negative lag. Report absolute error in microseconds.
ICC is zero-lag normalized correlation, with absolute error reported. Report
per-clip median and 95th percentile diagnostic errors. Numerical stereo acceptance
thresholds remain pending owner approval; no stereo acceptance is claimed.

Plan targets remain unchanged: integration mean SI-SDR ≥6 dB, positive per-stem
SI-SDRi, inference RTF ≤2, process-tree RAM ≤4 GB. Release: ≥9 dB, RTF ≤1,
RAM ≤2 GB. These are targets, not observed results. No target revision is approved.

## Hardware and execution

Proposed minimum reference: Intel i5-8250U, 4 cores / 8 threads, 8 GiB RAM,
Ubuntu 24.04 x86_64, AC power, balanced power profile, four inference threads.
Proposed recommended reference: Intel i5-12400, 6 cores / 12 threads, 16 GiB RAM,
same OS and power profile, six inference threads. Both selections are pending
approval and physical availability. Packaging on Windows/macOS needs separate
measurements; these proposed Linux references do not certify those platforms.
The actual development host is recorded in the [inventory](phase00/development-machine.json).
It is not either proposed reference machine. Absence of nvidia-smi does not prove
absence of every possible accelerator.

Record commit, model and input SHA-256, CPU/OS, dependency versions, power mode,
threads and environment. Time decode, preprocess, inference, reconstruction and
export separately; report end-to-end RTF as well. Run one process-cold and three
warm repetitions per selected duration, with no concurrent workloads; report all
runs and median. Sample process-tree RSS at 20 ms intervals, record sampling
limitations, and record scratch-disk high-water use. Wall time includes completion
and flushing outputs. Full resource and quality results require real inference.

Lossless outputs must have exactly matching sample counts, finite stereo samples,
three correctly labeled stems, no unintended clipping and unchanged source SHA-256.
Test variable durations, sample rates, mono conversion, asymmetric stereo, absent
stems, silence, long recordings, cancellation and malformed media. Verify local
operation with networking disabled after explicit provisioning. No benchmark has
been run. Synthetic contract fixtures cannot establish model quality.

## Resource planning

See [resource decisions](phase00/research-decisions.json): no large audio download,
paid compute or pilot is approved. Internet quota is unknown. One metadata transfer
is only a point observation. Reserve three times selected compressed bytes as a
conservative disk planning allowance, then calculate exact archive, decoded and
scratch sizes from manifests. Do not infer full-training time or cost before an
approved representative pilot yields measured throughput and peak memory.
