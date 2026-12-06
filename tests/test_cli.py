import hashlib
import json
import subprocess
import sys

from stemcut.cli.main import main


def test_doctor_never_claims_separation_ready(capsys):
    assert main(["doctor"]) == 2
    report = json.loads(capsys.readouterr().out)
    assert report["separation_ready"] is False
    assert report["model"]["available"] is False
    assert report["audio_device"]["checked"] is False
    assert report["network_required"] is False


def test_missing_media_tools(monkeypatch, capsys):
    monkeypatch.setattr("stemcut.app.diagnostics.shutil.which", lambda name: None)
    assert main(["doctor"]) == 2
    report = json.loads(capsys.readouterr().out)
    assert not any(t["available"] for t in report["media_tools"].values())


def test_tool_timeout(monkeypatch, capsys):
    monkeypatch.setattr("stemcut.app.diagnostics.shutil.which", lambda name: name)

    def timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired("tool", 1)

    monkeypatch.setattr("stemcut.app.diagnostics.subprocess.run", timeout)
    assert main(["doctor"]) == 2
    report = json.loads(capsys.readouterr().out)
    assert report["media_tools"]["ffmpeg"]["error"] == "version_check_failed_or_timed_out"


def test_private_manifest_content_not_echoed(tmp_path, capsys):
    path = tmp_path / "private-manifest.json"
    path.write_text('{"secret":"do-not-echo-me"}')
    assert main(["verify-model", str(path), str(tmp_path)]) == 1
    captured = capsys.readouterr()
    assert "do-not-echo-me" not in captured.err + captured.out
    assert str(tmp_path) not in captured.err


def test_oversized_manifest_is_rejected(tmp_path, capsys):
    path = tmp_path / "manifest.json"
    path.write_bytes(b" " * 65537)
    assert main(["verify-model", str(path), str(tmp_path)]) == 1
    assert not capsys.readouterr().out


def test_installed_entrypoint():
    result = subprocess.run(
        [sys.executable, "-m", "stemcut.cli.main", "--version"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.strip() == "0.0.1"


def test_integrity_success_does_not_claim_inference(tmp_path, capsys):
    content = b"inert unit-test bytes, not an ONNX model"
    (tmp_path / "inert.onnx").write_bytes(content)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "model_id": "integrity-test",
                "model_version": "1",
                "architecture": "not-a-model",
                "sample_rate": 48000,
                "format": "onnx",
                "artifact_name": "inert.onnx",
                "sha256": hashlib.sha256(content).hexdigest(),
                "size_bytes": len(content),
                "license_id": "test-only",
                "provenance_url": "https://example.org/test",
                "development_use_reviewed": True,
            }
        )
    )
    assert main(["verify-model", str(manifest), str(tmp_path)]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["integrity_verified"] is True
    assert result["inference_verified"] is False
    assert result["quality_verified"] is False
