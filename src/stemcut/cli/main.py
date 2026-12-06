"""Local diagnostics and inert artifact verification. No placeholder separation."""

import argparse
import json
import sys
from pathlib import Path

from pydantic import ValidationError

from stemcut import __version__
from stemcut.app.diagnostics import doctor
from stemcut.core.configuration import Settings, load_settings
from stemcut.core.contracts import ModelManifest
from stemcut.core.exceptions import StemCutError
from stemcut.security.artifacts import verify_artifact

MAX_MANIFEST_BYTES = 65536


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="StemCut research-stage diagnostics; no separator yet"
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--config", type=Path, help="Explicit local TOML settings")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser(
        "doctor", help="Check local prerequisites; nonzero until separation is ready"
    )
    verify = commands.add_parser("verify-model", help="Verify bytes only, not inference or quality")
    verify.add_argument("manifest", type=Path)
    verify.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    try:
        settings = load_settings(args.config) if args.config else Settings()
        if args.command == "doctor":
            report = doctor(settings)
            print(json.dumps(report, indent=2))
            return 0 if report["separation_ready"] else 2
        with args.manifest.open("rb") as stream:
            data = stream.read(MAX_MANIFEST_BYTES + 1)
        if len(data) > MAX_MANIFEST_BYTES:
            raise ValueError("Manifest exceeds 64 KiB limit")
        manifest = ModelManifest.model_validate_json(data)
        digest = verify_artifact(manifest, args.directory, settings)
        print(
            json.dumps(
                {
                    "integrity_verified": True,
                    "sha256": digest,
                    "inference_verified": False,
                    "quality_verified": False,
                }
            )
        )
        return 0
    except (OSError, ValueError, ValidationError, StemCutError):
        # Avoid echoing private paths, manifest content or credentials on errors.
        print(
            "Invalid configuration, manifest, or artifact. Check rights, size and SHA-256.",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
