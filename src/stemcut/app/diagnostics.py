"""Truthful environment checks with no media uploads or model execution."""

import importlib.metadata
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from platformdirs import PlatformDirs

from stemcut import __version__
from stemcut.core.configuration import Settings


def doctor(settings: Settings) -> dict[str, Any]:
    tools: dict[str, dict[str, Any]] = {}
    for name in ("ffmpeg", "ffprobe"):
        executable = shutil.which(name)
        entry: dict[str, Any] = {"available": False}
        if executable:
            try:
                result = subprocess.run(
                    [executable, "-version"],
                    capture_output=True,
                    text=True,
                    errors="replace",
                    timeout=settings.subprocess_timeout_seconds,
                    check=False,
                )
                entry = {
                    "available": result.returncode == 0,
                    "version": result.stdout.splitlines()[0][:512] if result.stdout else "",
                    "error": None if result.returncode == 0 else "version_check_failed",
                }
            except (OSError, subprocess.TimeoutExpired):
                entry["error"] = "version_check_failed_or_timed_out"
        tools[name] = entry
    dirs = PlatformDirs("StemCut", appauthor=False)
    return {
        "schema_version": 1,
        "version": __version__,
        "python": platform.python_version(),
        "python_supported": sys.version_info[:2] == (3, 12),
        "system": platform.system(),
        "machine": platform.machine(),
        "dependencies": {
            name: importlib.metadata.version(name) for name in ("numpy", "pydantic", "platformdirs")
        },
        "media_tools": tools,
        # Do not create directories or report private absolute paths by default.
        "app_directory_policy": {
            "data": bool(Path(dirs.user_data_dir).is_absolute()),
            "cache": bool(Path(dirs.user_cache_dir).is_absolute()),
        },
        "model": {"available": False, "reason": "No approved inference backend is implemented"},
        "audio_device": {"checked": False, "reason": "Playback phase not implemented"},
        "separation_ready": False,
        "network_required": False,
    }
