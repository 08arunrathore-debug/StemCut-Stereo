# Research foundation — checked 2026-12-06

Status: phase 00 **in progress**, G00 **not passed**. This is research evidence,
not implementation or product-performance evidence.

## Verified primary sources

1. [LiteCASS v1](https://arxiv.org/html/2609.23453v1), submitted 2026-09-20.
   Full HTML, architecture description, tables and figure references inspected.
   No official implementation/checkpoint link was identified in that source.
   Search did not establish an official release; absence is not proof none exists.
   The five-page PDF, two figures and three tables were reviewed; no separate
   supplement or author-provided artifact link was identified. Exact unknowns
   remain documented in the model specification.
2. [BandIt repository](https://github.com/kwatcharasupat/bandit-v2), inspected
   commit `d5563d9031e95fdaa3e5a73d5020b9a0df61adb6`. Apache-2.0 code;
   README links [weights v1](https://zenodo.org/records/12701995).
   Record metadata declares CC BY-SA 4.0 and seven 446,680,129-byte checkpoints.
   The multilingual file has upstream MD5 `fea2868787551b0cff36cfcf7c3622a3`.
   It has NOT been downloaded, deserialized, or independently evaluated.
   The upstream inference script uses CUDA and `torch.load` without an explicit
   safe-loading policy. It is not a production CPU/stereo adapter.
3. [DnR v3 code](https://github.com/kwatcharasupat/divide-and-remaster-v3), commit
   `548ed67df39cac7fcd221e97233d1ee3ee7c1887`. Code license Apache-2.0;
   README separately declares CC BY-SA 4.0 data and points to source-specific terms.
4. [DnR v3 multilingual validation/test 3.0.0](https://zenodo.org/records/12658755):
   47.4 GB advertised compressed files; test 31.9 GB, validation 15.5 GB,
   metadata 15.2 MB. Only the metadata archive was acquired and its published
   MD5 checked, then SHA-256 recorded. No audio was acquired. No waveform
   integrity or leakage result is claimed.

These sources require separate provenance review. Public accessibility is not
approval to redistribute a checkpoint or all upstream media. MD5 is a transfer
checksum, not an authenticity guarantee. Record trusted SHA-256 before import.

## Evidence and remaining actions

See the [phase-00 packet](phase00/README.md) and [report](phase00/report.md).
The metadata inspector found 6,000 train / 600 validation / 1,200 test scenes.
Candidate test IDs and CSV hashes are recorded; reference audio is not frozen.
Source-specific rights remain uncertain for selected corpora. Resolve per-event
permissions before training and keep model redistribution blocked meanwhile.
Author questions are prepared but unsent. No model inference or quality test ran.
