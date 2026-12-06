"""Audit local DnR metadata without extracting files or opening any audio.

This phase-00 research tool records scene identities and metadata hashes only.
It does not certify audio integrity, source rights, leakage, or separation quality.
"""

import argparse
import csv
import hashlib
import io
import json
import tarfile
from pathlib import Path, PurePosixPath

MAX_MEMBER_BYTES = 2 * 1024 * 1024
MAX_TOTAL_BYTES = 512 * 1024 * 1024
MAX_MEMBERS = 100000
PARTS = {"speech.csv", "music.csv", "sfx_fg.csv", "sfx_bg.csv"}


def inspect(archive: Path, *, limit: int = 200, seed: str = "stemcut-eval-v1") -> dict:
    if not 1 <= limit <= 10000:
        raise ValueError("Selection limit must be between 1 and 10000")
    scenes: dict[str, dict[str, dict[str, str]]] = {"train": {}, "val": {}, "test": {}}
    source_families: dict[str, int] = {}
    seen: set[str] = set()
    total = 0
    with tarfile.open(archive, "r|gz") as stream:
        for index, member in enumerate(stream):
            path = PurePosixPath(member.name)
            if (
                index >= MAX_MEMBERS
                or path.is_absolute()
                or ".." in path.parts
                or "\\" in member.name
                or ":" in member.name
                or path.as_posix() in seen
            ):
                raise ValueError("Unsafe or excessive metadata archive members")
            seen.add(path.as_posix())
            if member.isdir():
                continue
            if not member.isfile() or not 0 <= member.size <= MAX_MEMBER_BYTES:
                raise ValueError("Metadata archive contains non-regular or oversized data")
            total += member.size
            if total > MAX_TOTAL_BYTES:
                raise ValueError("Metadata archive exceeds declared expansion limit")
            parts = path.parts
            if (
                len(parts) != 5
                or parts[:2] != ("multi", "manifest")
                or parts[2] not in scenes
                or parts[4] not in PARTS
            ):
                continue
            handle = stream.extractfile(member)
            if handle is None:
                raise ValueError("Metadata member could not be read")
            with handle:
                data = handle.read(MAX_MEMBER_BYTES + 1)
            if len(data) != member.size:
                raise ValueError("Metadata member is truncated or oversized")
            scene = scenes[parts[2]].setdefault(parts[3], {})
            scene[parts[4]] = hashlib.sha256(data).hexdigest()
            rows = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
            if not rows.fieldnames or "file" not in rows.fieldnames:
                raise ValueError("Metadata manifest lacks a source filename column")
            for row in rows:
                source = row.get("file")
                if not source:
                    raise ValueError("Metadata event lacks a source filename")
                source_parts = PurePosixPath(source).parts
                audio_index = source_parts.index("audio") if "audio" in source_parts else -1
                family = source_parts[audio_index - 1] if audio_index > 0 else source_parts[0]
                source_families[family] = source_families.get(family, 0) + 1
    for split in scenes.values():
        for scene in split.values():
            if set(scene) != PARTS:
                raise ValueError("Scene lacks one or more required event manifests")
    if len(scenes["test"]) < limit:
        raise ValueError("Insufficient held-out scene identities")
    ranked = sorted(
        scenes["test"], key=lambda ident: hashlib.sha256(f"{seed}:{ident}".encode()).digest()
    )[:limit]
    digest = hashlib.sha256()
    with archive.open("rb") as source:
        while block := source.read(1024 * 1024):
            digest.update(block)
    return {
        "schema_version": 1,
        "archive_sha256": digest.hexdigest(),
        "archive_expanded_bytes": total,
        "archive_members": len(seen),
        "scene_counts": {name: len(value) for name, value in scenes.items()},
        "source_family_event_counts": dict(sorted(source_families.items())),
        "selection_seed": seed,
        "selection_algorithm": "first N scene IDs by SHA256(seed:scene_id) byte order",
        "selection": [
            {"scene_id": ident, "event_manifest_sha256": scenes["test"][ident]} for ident in ranked
        ],
        "audio_downloaded": False,
        "audio_integrity_verified": False,
        "rights_verified_per_event": False,
        "split_leakage_verified": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--limit", type=int, default=200)
    args = parser.parse_args()
    print(json.dumps(inspect(args.archive, limit=args.limit), indent=2))


if __name__ == "__main__":
    main()
