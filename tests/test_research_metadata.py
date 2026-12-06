import io
import tarfile
from pathlib import Path
from runpy import run_path

import pytest

inspect = run_path(str(Path(__file__).resolve().parents[1] / "scripts/inspect_dnr_metadata.py"))[
    "inspect"
]


def make_archive(path, members):
    with tarfile.open(path, "w:gz") as archive:
        for name, value in members:
            member = tarfile.TarInfo(name)
            if value is None:
                member.type = tarfile.SYMTYPE
                member.linkname = "/etc/passwd"
                archive.addfile(member)
            else:
                member.size = len(value)
                archive.addfile(member, io.BytesIO(value))


def test_metadata_selection_is_reproducible_and_not_audio_evidence(tmp_path):
    path = tmp_path / "metadata.tar.gz"
    members = [
        (f"multi/manifest/test/{scene}/{part}.csv", b"file\nsource/audio.wav\n")
        for scene in ("1", "2", "3")
        for part in ("speech", "music", "sfx_fg", "sfx_bg")
    ]
    make_archive(path, members)
    result = inspect(path, limit=2)
    assert result == inspect(path, limit=2)
    assert result["scene_counts"]["test"] == 3
    assert result["source_family_event_counts"] == {"source": 12}
    assert len(result["selection"]) == 2
    assert not result["audio_integrity_verified"]
    assert not result["rights_verified_per_event"]
    assert not result["split_leakage_verified"]


@pytest.mark.parametrize(
    "name,value",
    [
        ("../escape", b"x"),
        ("/absolute", b"x"),
        ("symbolic", None),
        ("a\\b", b"x"),
        ("huge", b"x" * (2 * 1024 * 1024 + 1)),
    ],
)
def test_archive_hazards_are_rejected_without_extraction(tmp_path, name, value):
    path = tmp_path / "metadata.tar.gz"
    make_archive(path, [(name, value)])
    with pytest.raises(ValueError):
        inspect(path, limit=1)
    assert not (tmp_path / "escape").exists()


def test_incomplete_scene_and_duplicate_members_are_rejected(tmp_path):
    path = tmp_path / "metadata.tar.gz"
    name = "multi/manifest/test/1/speech.csv"
    for members in ([(name, b"file\nx\n")], [(name, b"file\nx\n"), (name, b"file\nx\n")]):
        make_archive(path, members)
        with pytest.raises(ValueError):
            inspect(path, limit=1)


def test_normalized_duplicate_members_are_rejected(tmp_path):
    path = tmp_path / "metadata.tar.gz"
    name = "multi/manifest/test/1/speech.csv"
    alias = "multi/manifest/test/1/./speech.csv"
    make_archive(path, [(name, b"file\nx\n"), (alias, b"file\ny\n")])
    with pytest.raises(ValueError, match="Unsafe"):
        inspect(path, limit=1)


@pytest.mark.parametrize("payload", [b"other\n", b'file\n""\n'])
def test_malformed_source_records_are_rejected(tmp_path, payload):
    path = tmp_path / "metadata.tar.gz"
    make_archive(path, [("multi/manifest/test/1/speech.csv", payload)])
    with pytest.raises(ValueError, match="source filename"):
        inspect(path, limit=1)


@pytest.mark.parametrize("bound", ["MAX_MEMBERS", "MAX_TOTAL_BYTES"])
def test_archive_resource_bounds_are_enforced(tmp_path, monkeypatch, bound):
    path = tmp_path / "metadata.tar.gz"
    make_archive(path, [("one", b"123"), ("two", b"456")])
    monkeypatch.setitem(inspect.__globals__, bound, 1)
    with pytest.raises(ValueError):
        inspect(path, limit=1)


def test_absolute_upstream_source_path_identifies_family(tmp_path):
    path = tmp_path / "metadata.tar.gz"
    members = [
        (f"multi/manifest/test/1/{part}.csv", b"file\n/root/corpus/audio/clip.wav\n")
        for part in ("speech", "music", "sfx_fg", "sfx_bg")
    ]
    make_archive(path, members)
    assert inspect(path, limit=1)["source_family_event_counts"] == {"corpus": 4}
