"""Fail if tracked files contain obvious secrets or large/generated artifacts.

Not a complete secret scanner or malware audit. Reads at most 2 MiB per file.
"""

import re
import subprocess
from pathlib import Path

MAX_BYTES = 2 * 1024 * 1024
FORBIDDEN = {".onnx", ".ckpt", ".pth", ".pt", ".safetensors", ".mp4", ".mp3"}
KEY = re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")


def inspect(path: Path) -> str | None:
    if path.is_symlink():
        return "tracked symlink requires explicit review"
    if path.stat().st_size > MAX_BYTES:
        return "file exceeds repository size limit"
    if path.suffix.lower() in FORBIDDEN or path.name.startswith(".env"):
        return "generated artifact or environment file"
    if KEY.search(path.read_bytes()):
        return "private key marker"
    return None


def main() -> int:
    result = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True)
    failures = []
    for name in result.stdout.decode("utf-8").split("\0"):
        if name and Path(name).exists():
            if reason := inspect(Path(name)):
                failures.append(f"{name}: {reason}")
    print("\n".join(failures) if failures else "Repository artifact checks passed")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
