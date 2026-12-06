"""Stable application errors; never treat failure as completed processing."""


class StemCutError(Exception):
    """Base for errors safe to map at an application boundary."""


class ContractError(StemCutError):
    """An input or backend violates a declared contract."""


class ArtifactError(StemCutError):
    """An artifact is missing, unsafe, or does not match trusted metadata."""


class CancelledError(StemCutError):
    """Cooperative cancellation observed at a safe boundary."""
