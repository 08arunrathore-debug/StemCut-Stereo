# Phase 01 — repository and foundations

Status: **in_progress**. G01 **not passed**. Infrastructure proceeds independently
of G00 as allowed in the plan. Checked locally on Linux x86_64, 2026-12-06.

## Implementation and files

- `pyproject.toml`, `uv.lock`, `.python-version`: pinned CPython 3.12.16, locked
  core/development dependencies and separated, currently empty desktop/train
  groups. No compatibility claim for unselected training/Qt dependencies.
- `src/stemcut/core/`: strict immutable audio, media, model, separation, stem,
  export and progress schemas, configuration, typed error and backend/event
  protocols. Canonical order dialogue/music/SFX, explicit mono duplication,
  multichannel rejection and blockwise finite-array validation.
- `src/stemcut/security/artifacts.py`: bounded 1 MiB reads for SHA-256, size cap,
  regular-file/link checks and change detection. No deserialization or activation.
- `src/stemcut/jobs/cancellation.py`: thread-safe cooperative cancellation.
- `src/stemcut/app/diagnostics.py`, `cli/main.py`: local environment/media-tool
  diagnostics, help/version, bounded settings/manifests, sanitized error text.
  `doctor` exits 2 because no model is available; does not claim success.
- `tests/`: property-based deterministic arbitrary-length/rate contracts,
  invalid/channel/schema/finite-value checks, artifact and CLI regressions, plan
  fingerprint and complete 401-task inventory checks, repository guard tests.
- `.github/`, `.pre-commit-config.yaml`, `scripts/check_repository.py`:
  least-privilege cross-platform CI definitions, immutable action revisions,
  issue/PR templates and private-key/generated-artifact/size guard.
- README, CONTRIBUTING, CHANGELOG, status ledger, dependency inventory and this
  report document the exact delivered scope and unresolved gates.

## Architecture decisions

No global model sample rate, data fixture special cases, normalization, fabricated
audio, cloud service or hidden telemetry. Metadata schemas do not process media.
Array validation bounds temporary memory, not the allocation of a future media
engine. Every model-native decision remains behind a backend adapter. Trusted
manifest bytes/digests are required externally; hashes are not origin signatures.
No upstream model code is vendored or checkpoint loaded. Existing license retained.

## Actual verification

| Command/check | Actual result |
|---|---|
| `uv sync --locked --group dev` | Pass on Linux; 55-package resolution including project/build ecosystem |
| `uv run --locked pytest --cov --cov-report=term-missing` | 59 passed; 97% reported branch-aware coverage of current package |
| `uv run --locked mypy` | Pass, 13 source files |
| `uv run --locked ruff check .` | Pass |
| `uv run --locked ruff format --check .` | Pass |
| `uv run --locked stemcut --version` | 0.0.1 |
| `uv run --locked stemcut doctor` | Intentional exit 2; FFmpeg/FFprobe found, separation unavailable |
| Runtime requirements export + `pip-audit --disable-pip` | Pass, no known vulnerabilities reported for 7 Python runtime dependencies |
| Development requirements export + `pip-audit --disable-pip` | Pass, no known vulnerabilities reported at check time |
| `uv build` | Source distribution and Python wheel built |
| Fresh temporary venv wheel install, version and doctor | Pass; doctor intentionally exit 2; pytest/torch/PySide6 absent from runtime environment |
| Repository guard, pre-commit checks and staged whitespace check | Pass; private/generated/large artifact guard and Ruff hooks |
| Windows/macOS CI or installed desktop workflow | **Not run**, no local platforms or desktop implementation |
| Real model inference / separation quality / CPU RTF | **Not run**, no validated artifact/references |

Initial checks exposed type errors, a test-module import problem, and formatting
of Python snippets embedded in the approved plan. Code/imports were corrected;
the plan was restored byte-for-byte and excluded from source formatting. The
fingerprint test remained intact. Markdown hard-line-break whitespace in the
verbatim plan is explicitly allowed with a path-specific Git attribute; other
files retain normal whitespace checks. No failing test was removed or weakened.

Generated local audit/test/doctor records are under ignored `local-reports/`.
The committed dependency inventory captures exact runtime metadata. Audit results
are time-bound advisory lookups, not a security certification; native libraries,
FFmpeg and future model artifacts still require independent review.

## Security, performance and unresolved limits

- No source media was processed or modified. No real separation benchmark exists.
- Diagnostic executable lookup trusts local PATH. Its version check has a timeout;
  it is not a malicious-binary sandbox. Runtime media worker isolation remains open.
- POSIX artifact opens use O_NOFOLLOW when available; cross-platform hostile
  filesystem races and ONNX external data/operator safety require runtime review.
- Model rights flags describe reviewed metadata, not a cryptographic authorization
  system. No registry import or model-quality approval is implemented.
- No full filesystem abstraction, atomic project storage, application/cache/temp
  lifecycle, redacted structured logs, diagnostic export or device enumeration yet.
- No Qt bootstrap, separation engine, trained weights, audio playback or desktop UI.
- No long-media RAM measurement, installed-application test or OS certification.
- Desktop/train dependency groups intentionally empty; no model-specific runtime
  dependency should be selected before its compatibility review.

## Acceptance and next tasks

Passed locally: foundational schema/security tests, lint/type checks, dependency
advisory checks and clean Linux Python-wheel diagnostic install. These do not
pass G00, G01, G08, or any release gate.

Next: finish independent SC-01.03/04 services and explicit supported-platform
environment decisions; resolve G00 artifact/rights/specification and freeze the
benchmark before dependent dataset/model implementation. Training, model loading,
quality evaluation and full GUI remain blocked behind their proper dependencies.
