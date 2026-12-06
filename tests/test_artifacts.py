"""Inert bytes exercise integrity only; never presented as model inference."""

import hashlib

import pytest

from stemcut.core.configuration import Settings
from stemcut.core.contracts import ModelManifest
from stemcut.core.exceptions import ArtifactError
from stemcut.security.artifacts import verify_artifact


def make_manifest(data, **overrides):
    fields = dict(
        model_id="test-integrity-only",
        model_version="1",
        architecture="not-a-model",
        sample_rate=32000,
        format="onnx",
        artifact_name="inert.onnx",
        sha256=hashlib.sha256(data).hexdigest(),
        size_bytes=len(data),
        license_id="test-only",
        provenance_url="https://example.org/inert",
        development_use_reviewed=True,
    )
    return ModelManifest(**{**fields, **overrides})


@pytest.mark.parametrize("length", [1, 17, 65537, 1024 * 1024 + 17])
def test_regular_artifact_integrity(tmp_path, length):
    data = b"a" * length
    path = tmp_path / "inert.onnx"
    path.write_bytes(data)
    manifest = make_manifest(data)
    assert verify_artifact(manifest, tmp_path, Settings()) == manifest.sha256


def test_wrong_hash_size_missing_and_limit(tmp_path):
    data = b"inert bytes not a real ONNX model"
    path = tmp_path / "inert.onnx"
    path.write_bytes(data)
    for changes in (
        {"sha256": "0" * 64},
        {"size_bytes": len(data) + 1},
        {"development_use_reviewed": False},
    ):
        with pytest.raises(ArtifactError):
            verify_artifact(make_manifest(data, **changes), tmp_path, Settings())
    with pytest.raises(ArtifactError):
        verify_artifact(make_manifest(data), tmp_path, Settings(max_model_bytes=1))
    path.unlink()
    with pytest.raises(ArtifactError):
        verify_artifact(make_manifest(data), tmp_path, Settings())


def test_links_and_directories_are_not_models(tmp_path):
    path = tmp_path / "inert.onnx"
    target = tmp_path / "real"
    target.write_bytes(b"a")
    try:
        path.symlink_to(target)
    except OSError:
        pytest.skip("OS/user does not permit symlink creation")
    with pytest.raises(ArtifactError):
        verify_artifact(make_manifest(b"a"), tmp_path, Settings())
    path.unlink()
    path.mkdir()
    with pytest.raises(ArtifactError):
        verify_artifact(make_manifest(b"a"), tmp_path, Settings())
