"""Versioned schemas. None of these metadata records execute a model."""

from pathlib import Path
from typing import Annotated, Literal, Protocol

import numpy as np
from numpy.typing import NDArray
from pydantic import BaseModel, ConfigDict, Field, model_validator

from stemcut.core.exceptions import ContractError

STEMS: tuple[Literal["dialogue"], Literal["music"], Literal["sfx"]] = ("dialogue", "music", "sfx")
FloatAudio = NDArray[np.float32]
PositiveInt = Annotated[int, Field(gt=0)]
Identifier = Annotated[str, Field(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9._-]{0,127}$")]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, allow_inf_nan=False)

    @model_validator(mode="before")
    @classmethod
    def strict_integer_literals(cls, value: object) -> object:
        # Pydantic Literal[1] otherwise permits True and 1.0 through equality.
        if isinstance(value, dict):
            for name in ("schema_version", "channels", "bit_depth"):
                if name in value and type(value[name]) is not int:
                    raise ValueError(f"{name} must be an integer, not a coerced literal")
        return value


class AudioSpec(Record):
    sample_rate: PositiveInt
    channels: PositiveInt
    samples: PositiveInt


class MediaStream(Record):
    path: Path
    stream_index: Annotated[int, Field(ge=0)]
    spec: AudioSpec
    start_pts: int | None = None
    time_base: Annotated[str, Field(pattern=r"^[1-9][0-9]*/[1-9][0-9]*$")] | None = None


class ModelManifest(Record):
    schema_version: Literal[1] = 1
    model_id: Identifier
    model_version: Identifier
    architecture: Annotated[str, Field(min_length=1, max_length=256)]
    sample_rate: PositiveInt
    format: Literal["onnx"]
    artifact_name: Annotated[str, Field(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9._-]*\.onnx$")]
    sha256: Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
    size_bytes: PositiveInt
    stems: tuple[Literal["dialogue"], Literal["music"], Literal["sfx"]] = STEMS
    channels: Literal[2] = 2
    license_id: Annotated[str, Field(min_length=1, max_length=256)]
    provenance_url: Annotated[str, Field(pattern=r"^https://[^\s]+$", max_length=2048)]
    development_use_reviewed: bool = False
    redistribution_reviewed: bool = False


class SeparationRequest(Record):
    schema_version: Literal[1] = 1
    source: MediaStream
    output_directory: Path
    model_id: Identifier
    mono_policy: Literal["duplicate", "reject"] = "reject"
    multichannel_policy: Literal["reject"] = "reject"

    @model_validator(mode="after")
    def supported_channels(self) -> "SeparationRequest":
        if self.source.spec.channels > 2:
            raise ValueError("Multichannel input is unsupported; no implicit downmix")
        if self.source.spec.channels == 1 and self.mono_policy != "duplicate":
            raise ValueError("Mono input requires explicit duplicate policy")
        return self


class StemSet(Record):
    schema_version: Literal[1] = 1
    spec: AudioSpec
    dialogue: Path
    music: Path
    sfx: Path
    model_id: Identifier
    model_sha256: Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]

    @model_validator(mode="after")
    def stereo_and_distinct(self) -> "StemSet":
        if self.spec.channels != 2:
            raise ValueError("Stem outputs must be stereo")
        if len({self.dialogue, self.music, self.sfx}) != 3:
            raise ValueError("Stem output paths must be distinct")
        return self


class ExportRequest(Record):
    schema_version: Literal[1] = 1
    destination: Path
    sample_rate: PositiveInt
    format: Literal["wav", "flac"]
    bit_depth: Literal[16, 24, 32] = 24
    clipping_policy: Literal["reject", "warn"] = "reject"

    @model_validator(mode="after")
    def supported_encoding(self) -> "ExportRequest":
        if self.format == "flac" and self.bit_depth == 32:
            raise ValueError("32-bit FLAC is not an approved export encoding")
        return self


class JobProgress(Record):
    job_id: Identifier
    stage: Literal[
        "queued",
        "validating",
        "decoding",
        "separating",
        "reconstructing",
        "committing",
        "completed",
        "failed",
        "cancelled",
    ]
    fraction: Annotated[float, Field(ge=0, le=1)]

    @model_validator(mode="after")
    def completion(self) -> "JobProgress":
        if self.stage == "completed" and self.fraction != 1.0:
            raise ValueError("Completed jobs require fraction 1")
        return self


class SeparationBackend(Protocol):
    """Real implementations must obey the validated batch contract."""

    @property
    def manifest(self) -> ModelManifest: ...

    def separate(self, batch: FloatAudio) -> FloatAudio: ...


class EventSink(Protocol):
    def emit(self, progress: JobProgress) -> None: ...


def validate_audio_batch(
    audio: FloatAudio,
    *,
    output: bool = False,
    batch_size: int | None = None,
    samples: int | None = None,
) -> None:
    """Validate shape and finite float32 samples with bounded temporary memory.

    Does not normalize, collapse channels, change order or copy the whole batch.
    The caller controls batch allocation; this is not a long-file media engine.
    """
    if not isinstance(audio, np.ndarray) or audio.dtype != np.float32:
        raise ContractError("Expected a float32 ndarray")
    expected_tail = (3, 2) if output else (2,)
    if audio.ndim != len(expected_tail) + 2 or tuple(audio.shape[1:-1]) != expected_tail:
        raise ContractError("Expected [B,3,2,T] output" if output else "Expected [B,2,T] input")
    if audio.shape[0] <= 0 or audio.shape[-1] <= 0:
        raise ContractError("Empty batches or waveforms are unsupported")
    if batch_size is not None and audio.shape[0] != batch_size:
        raise ContractError("Output batch count differs from input")
    if samples is not None and audio.shape[-1] != samples:
        raise ContractError("Output sample count differs from input")
    # nditer buffers also handle non-contiguous arrays without a full ravel copy.
    for block in np.nditer(
        audio, flags=["external_loop", "buffered"], op_flags=("readonly",), buffersize=65536
    ):
        if not np.isfinite(block).all():
            raise ContractError("Audio contains NaN or infinity")
