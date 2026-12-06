# Model specification

Source: [LiteCASS v1 sections 2–3](https://arxiv.org/html/2609.23453v1).
Statuses distinguish published facts from unresolved implementation choices.

| Field | Value/status |
|---|---|
| Inputs/outputs | Published: stereo mixture; dialogue, music, SFX stereo estimates |
| Native rate | Published: 48 kHz |
| DFT / bins | Published: 2048 / 1025 |
| Hop | Published rounded duration 10.7 ms; exact 512 samples is inferred, unconfirmed |
| Window | Published rounded duration 42.7 ms; function/centering/padding unknown |
| Subbands | Published K8 default; Nyquist removed, contiguous fold, padding on restore |
| Backbone | Published five blocks; two convolutions each; average pooling; transpose-convolution decoder |
| Channels | Published [KC,32,64,64,64,64] |
| Mask | Published magnitude features, sigmoid real masks applied to complex spectra |
| Hierarchy | Published dialogue/non-speech then music/SFX from predicted non-speech |
| Training | Published 512 frames, 200 epochs, batch 64, Adam, 2 warm-up epochs |
| Learning rate | Published peak 1e-4, cosine to 1e-6 |
| Loss | Published waveform L1 incl. intermediate non-speech; weights 0.3/1/1 reported separately |
| Unresolved | Exact intermediate weight, reduction, padding, Nyquist mask value, random seeds, spatialization distributions |

No architecture is implemented yet. Any independent choice must be recorded in
a configuration and ADR before implementation; it must not be called an exact
reproduction. Model metadata has no default native rate until an artifact is selected.
Paper measurements are not StemCut measurements and are not release targets achieved.

## Figure 2 observations

The rendered v1 PDF distinguishes pointwise → BN → ReLU → depthwise → BN →
ReLU (BP) from depthwise → BN → ReLU → pointwise → BN → ReLU (DW).
The standard block depicts Conv → ReLU → Conv → ReLU → BN. Outer encoder
blocks use separable convolutions and outer decoder blocks are marked BP;
inner blocks use standard convolutions. These are observations of the published
figure, not verified executable layer definitions. Kernel sizes, biases, skip
fusion and precise decoder widths remain unspecified.

Both stages use independent sigmoid masks, rather than a complementary-mask
constraint: first speech/non-speech from mixture features, then music/SFX from
estimated non-speech features. Masks multiply the corresponding complex spectra.
The paper's unweighted four-term loss equation and separately stated stem weights
leave the intermediate non-speech coefficient unresolved. Stereo spatialization
mentions constant-power panning, Haas delay and mid/side widening without complete
sampling distributions. Exact reproduction cannot be asserted from these details.

No published benchmark number is a StemCut measurement. The pinned PDF digest and
retrieval record are in the [source evidence](phase00/source-evidence.json).
