# Shipping dependency strategy

Phase-00 design review, 2026-12-06. No binaries are distributed by this decision.
Exact platform locks, binary notices/SBOM, build audits and installation evidence
remain required in their implementation/release phases.

## Selected policy

- **FFmpeg/FFprobe:** Separate local subprocesses. Do not bundle the installed
  Ubuntu GPL-enabled build. Proposed release recipe: shared LGPL configuration,
  `--disable-gpl --disable-nonfree --disable-autodetect --enable-shared --disable-static`.
  Audit explicit enabled libraries/codecs and exact source per OS. Exclude x264,
  x265 and other GPL/nonfree libraries from this recipe; video stream-copy and
  native compatible encoding paths require actual export tests later. Optional
  MP3 encoding is not promised. Preserve license/source/build configuration and
  provide matching source obligations with any distributed binaries. Patent and
  jurisdiction questions are not resolved by LGPL compliance alone.
- **Qt:** PySide6 Essentials only for initial Core/Gui/Widgets; candidate metadata
  6.12.1 reports LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only. Use the LGPL path
  only for modules confirmed eligible. Exclude GPL-only Addons/modules and any
  static linking without a separate reviewed decision. Keep dynamically replaceable
  Qt libraries in a one-folder package; preserve notices, relevant sources and
  user replacement/relinking rights. Do not apply the application's noncommercial
  restriction to third-party libraries. Final module/wheel review is still needed.
- **ONNX Runtime:** Candidate 1.32.0 metadata reports MIT. Audit transitive native
  dependencies/operators and required notices before a model is enabled. No ORT
  package is installed solely for this phase.
- **NumPy/SciPy:** Existing NumPy runtime version/license expression remains in
  the dependency inventory. Candidate SciPy 1.18.1 metadata contains BSD-family
  notices plus bundled library obligations. Audit the selected wheel, including
  BLAS/LAPACK/OpenMP native code, not only the top-level Python package license.
- **Playback:** Candidate SoundDevice 0.5.6 reports MIT. PortAudio's separate
  [upstream license](https://www.portaudio.com/license.html) and actual bundled
  build/device support require their own notices and platform tests.
- **Packaging:** Candidate PyInstaller 6.22.3 uses GPL with the documented special
  exception. The exception does not override any bundled dependency's obligations.
  Prefer one-folder packaging to support inspection and library replacement.

The chosen original-code license remains the existing PolyForm Noncommercial
1.0.0; third-party code/data/weights keep their own terms. No relicensing applied.

## Acquisition and integrity policy

Use explicit user/developer provisioning from primary registries/official project
releases. Lock exact versions and hashes per target, retain source/attribution,
and run advisory/native artifact audits. Never trust a checkpoint by extension,
MD5 alone, or a self-authored manifest. Verify a trusted SHA-256/size before any
safe-format conversion; no pickle execution on downloaded artifacts. ONNX itself
needs external-data path, operator, shape and resource checks. An unknown asset
is quarantined, not silently substituted or approved.

## Evidence and sources

Local FFmpeg 8.0.1-3ubuntu2 flags include `--enable-gpl`, libx264 and libx265;
therefore that binary is development-only under this policy. Candidate Python
versions/licenses were read from PyPI JSON on the check date, not installed or
advertised as a supported bundle.

- [FFmpeg legal guidance](https://ffmpeg.org/legal.html)
- [Qt for Python license notices](https://doc.qt.io/qtforpython-6/licenses.html)
- [Qt LGPL obligations](https://www.qt.io/licensing/open-source-lgpl-obligations)
- [PyInstaller license/exception](https://pyinstaller.org/en/stable/license.html)
- [ONNX Runtime repository license](https://github.com/microsoft/onnxruntime/blob/main/LICENSE)
