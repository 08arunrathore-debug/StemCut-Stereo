"""Inspect inert model bytes only. Never import, execute, or unpickle them."""

import hashlib
import os
import stat
from pathlib import Path

from stemcut.core.configuration import Settings
from stemcut.core.contracts import ModelManifest
from stemcut.core.exceptions import ArtifactError


def verify_artifact(manifest: ModelManifest, directory: Path, settings: Settings) -> str:
    """Check a single regular ONNX file against an externally trusted manifest.

    This is integrity checking, not model execution, provenance authentication,
    ONNX operator validation, quality approval, or import into an active registry.
    A later runtime must verify again at its own loading boundary.
    """
    if not manifest.development_use_reviewed:
        raise ArtifactError("Development-use rights have not been reviewed")
    if manifest.size_bytes > settings.max_model_bytes:
        raise ArtifactError("Model exceeds configured byte limit")
    path = directory / manifest.artifact_name
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    # The precheck also rejects links on platforms without O_NOFOLLOW. It is
    # defense in depth, not a cross-platform guarantee against hostile local races.
    try:
        if path.is_symlink() or not stat.S_ISREG(path.lstat().st_mode):
            raise ArtifactError("Model must be a regular file, not a link or device")
        descriptor = os.open(path, flags)
        with os.fdopen(descriptor, "rb") as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode) or before.st_size != manifest.size_bytes:
                raise ArtifactError("Model size/type does not match manifest")
            digest = hashlib.sha256()
            count = 0
            while block := stream.read(min(1024 * 1024, settings.max_model_bytes - count + 1)):
                count += len(block)
                if count > manifest.size_bytes:
                    raise ArtifactError("Model changed or exceeded declared size")
                digest.update(block)
            after = os.fstat(stream.fileno())
            if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                raise ArtifactError("Model changed during verification")
        if count != manifest.size_bytes or digest.hexdigest() != manifest.sha256:
            raise ArtifactError("Model SHA-256/size does not match manifest")
        return digest.hexdigest()
    except OSError as exc:
        raise ArtifactError("Model could not be read as a regular local file") from exc
