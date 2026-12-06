from pathlib import Path
from runpy import run_path

guard = Path(__file__).resolve().parents[1] / "scripts/check_repository.py"
inspect = run_path(str(guard))["inspect"]


def test_private_key_artifact_and_file_size_guard(tmp_path):
    path = tmp_path / "source.txt"
    path.write_bytes(b"-----BEGIN " + b"PRIVATE KEY-----")
    assert inspect(path) == "private key marker"
    path.write_bytes(b"a" * (2 * 1024 * 1024 + 1))
    assert inspect(path) == "file exceeds repository size limit"
    path = tmp_path / "model.ckpt"
    path.write_bytes(b"not executable")
    assert inspect(path) == "generated artifact or environment file"
    path = tmp_path / "safe.txt"
    path.write_text("ordinary source")
    assert inspect(path) is None
