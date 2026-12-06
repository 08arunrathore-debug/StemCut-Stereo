"""Local-only, validated configuration without implicit network provisioning."""

import tomllib
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field

from stemcut.core.contracts import PositiveInt, Record


class Settings(Record):
    schema_version: Literal[1] = 1
    threads: Annotated[int, Field(ge=1, le=64)] = 1
    max_model_bytes: PositiveInt = 1024 * 1024 * 1024
    subprocess_timeout_seconds: Annotated[float, Field(gt=0, le=60)] = 5.0
    diagnostics_enabled: bool = False


def load_settings(path: Path) -> Settings:
    """Missing explicit settings file is an error, not a silent fallback."""
    with path.open("rb") as stream:
        data = stream.read(65537)
    if len(data) > 65536:
        raise ValueError("Settings file exceeds 64 KiB limit")
    return Settings.model_validate(tomllib.loads(data.decode("utf-8")))
