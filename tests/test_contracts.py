from pathlib import Path

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st
from pydantic import ValidationError

from stemcut.core.configuration import Settings, load_settings
from stemcut.core.contracts import (
    AudioSpec,
    ExportRequest,
    JobProgress,
    MediaStream,
    ModelManifest,
    SeparationRequest,
    StemSet,
    validate_audio_batch,
)
from stemcut.core.exceptions import CancelledError, ContractError
from stemcut.jobs.cancellation import CancellationToken


@given(rate=st.integers(1, 768000), length=st.integers(1, 10**12), channels=st.integers(1, 64))
def test_audio_spec_arbitrary_metadata_round_trip(rate, length, channels):
    spec = AudioSpec(sample_rate=rate, samples=length, channels=channels)
    assert AudioSpec.model_validate_json(spec.model_dump_json()) == spec


@pytest.mark.parametrize("field", ["samples", "channels", "sample_rate"])
@pytest.mark.parametrize("value", [0, -1, True, 1.5, "2"])
def test_audio_spec_rejects_invalid_types_and_ranges(field, value):
    data = dict(sample_rate=44100, samples=100, channels=2)
    data[field] = value
    with pytest.raises(ValidationError):
        AudioSpec(**data)


def stream(channels=2):
    return MediaStream(
        path=Path("input.wav"),
        stream_index=0,
        spec=AudioSpec(sample_rate=32000, samples=7, channels=channels),
    )


def test_no_implicit_channel_conversion():
    for channels in (1, 3, 6):
        with pytest.raises(ValidationError):
            SeparationRequest(source=stream(channels), output_directory=Path("out"), model_id="x")
    request = SeparationRequest(
        source=stream(1), output_directory=Path("out"), model_id="x", mono_policy="duplicate"
    )
    assert request.source.spec.channels == 1
    assert SeparationRequest.model_validate_json(request.model_dump_json()) == request


@pytest.mark.parametrize("time_base", ["0/1", "1/0", "abc", "-1/2"])
def test_invalid_time_base(time_base):
    with pytest.raises(ValidationError):
        MediaStream(**{**stream().model_dump(), "time_base": time_base})


@given(batch=st.integers(1, 3), samples=st.integers(1, 4000))
def test_arbitrary_batch_lengths_and_noncontiguous_views(batch, samples):
    audio = np.zeros((batch, 2, samples * 2), dtype=np.float32)[..., ::2]
    validate_audio_batch(audio)
    result = np.zeros((batch, 3, 2, samples), dtype=np.float32)
    validate_audio_batch(result, output=True, batch_size=batch, samples=samples)


@pytest.mark.parametrize(
    "array",
    [
        np.zeros((1, 2, 4)),
        np.zeros((0, 2, 4), np.float32),
        np.zeros((1, 2, 0), np.float32),
        np.zeros((1, 1, 4), np.float32),
        np.zeros((1, 4), np.float32),
    ],
)
def test_bad_batch_shapes(array):
    with pytest.raises(ContractError):
        validate_audio_batch(array)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -float("inf")])
def test_nonfinite_samples_even_in_later_blocks(value):
    audio = np.zeros((1, 2, 150000), np.float32)
    audio[0, 1, -1] = value
    with pytest.raises(ContractError):
        validate_audio_batch(audio)


def test_output_length_and_batch_must_match():
    array = np.zeros((2, 3, 2, 20), np.float32)
    for kwargs in ({"samples": 19}, {"batch_size": 1}):
        with pytest.raises(ContractError):
            validate_audio_batch(array, output=True, **kwargs)


def test_overrange_is_not_silently_normalized():
    audio = np.full((1, 2, 17), 3.25, np.float32)
    validate_audio_batch(audio)
    assert np.all(audio == 3.25)


def test_settings_reject_unknown_future_schema_and_nonfinite():
    for data in (
        {"schema_version": 2},
        {"schema_version": True},
        {"schema_version": 1.0},
        {"threads": 0},
        {"telemetry": True},
        {"subprocess_timeout_seconds": float("nan")},
    ):
        with pytest.raises(ValidationError):
            Settings(**data)


def test_load_explicit_toml(tmp_path):
    path = tmp_path / "settings.toml"
    path.write_text("threads = 2\n")
    assert load_settings(path).threads == 2
    with pytest.raises(FileNotFoundError):
        load_settings(tmp_path / "missing")
    path.write_bytes(b" " * 65537)
    with pytest.raises(ValueError, match="limit"):
        load_settings(path)


def test_stem_output_paths_and_encoding():
    spec = AudioSpec(sample_rate=48000, channels=2, samples=100)
    base = dict(
        spec=spec,
        dialogue=Path("d.wav"),
        music=Path("m.wav"),
        sfx=Path("s.wav"),
        model_id="research-v1",
        model_sha256="a" * 64,
    )
    assert StemSet(**base).spec.samples == 100
    with pytest.raises(ValidationError):
        StemSet(**{**base, "music": Path("d.wav")})
    with pytest.raises(ValidationError):
        StemSet(**{**base, "spec": AudioSpec(sample_rate=48000, channels=1, samples=100)})
    with pytest.raises(ValidationError):
        ExportRequest(destination=Path("x.flac"), sample_rate=48000, format="flac", bit_depth=32)


def test_cancellation_is_explicit_and_repeatable():
    token = CancellationToken()
    token.raise_if_cancelled()
    token.cancel()
    token.cancel()
    with pytest.raises(CancelledError):
        token.raise_if_cancelled()


def test_job_progress_and_completion():
    assert JobProgress(job_id="a-1", stage="completed", fraction=1.0).fraction == 1.0
    for fraction in (-0.1, 1.1, float("nan"), 0.5):
        with pytest.raises(ValidationError):
            JobProgress(job_id="a-1", stage="completed", fraction=fraction)


@pytest.mark.parametrize(
    "changes",
    [
        {"stems": ["music", "dialogue", "sfx"]},
        {"channels": 1},
        {"schema_version": 2},
        {"artifact_name": "../model.onnx"},
        {"artifact_name": "model.pkl"},
        {"artifact_name": "C:\\model.onnx"},
        {"sha256": "not-a-hash"},
    ],
)
def test_manifest_strict_boundary(changes):
    data = dict(
        model_id="x",
        model_version="1",
        architecture="unvalidated",
        sample_rate=48000,
        format="onnx",
        artifact_name="model.onnx",
        sha256="0" * 64,
        size_bytes=1,
        license_id="review-pending",
        provenance_url="https://example.org/model",
    )
    with pytest.raises(ValidationError):
        ModelManifest.model_validate_json(__import__("json").dumps({**data, **changes}))
