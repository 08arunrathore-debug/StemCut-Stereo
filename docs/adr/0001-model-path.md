# ADR 0001: Research-first model path, no fallback inference

Status: provisional, 2026-12-06. Decision applies to development only.

The supplied plan permits acquired LiteCASS (A), independent reproduction (B),
or a clearly named compatible baseline (C). No official LiteCASS artifact has
been verified. BandIt code/weights exist; inspected mono/channel-batching behavior
and whole-output allocation do not meet joint-stereo/bounded-memory requirements.
Redistribution obligations remain unresolved. Neither candidate is enabled.

Prefer Path B research while continuing to look for Path A. Path C needs an
explicit adapter decision after provenance and real stereo tests; never silently
rename BandIt to LiteCASS. This is not approval of a trained model or a frozen
benchmark. Preserve the existing source license. Do not download large data,
load external checkpoints, train on unreviewed sources, or provision paid compute.

Foundation contracts and diagnostics may proceed independently per phase 01.
No separation backend will be advertised until real inference, quality and
resource evidence exists. A failed/missing model must produce an actionable
error, never fake stems, source passthrough or silence.
