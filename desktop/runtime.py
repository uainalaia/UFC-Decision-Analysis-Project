"""Isolated per-user resources for the desktop edition."""

import hashlib
import json
import os
import shutil
import socket
import sys
import tempfile
from pathlib import Path, PurePosixPath

APP_NAME = "MMA Decision Lab"
VERSION = "1.0.0"
AUTHOR = "Omar"
RUNTIME_PACKAGES = (
    "numpy",
    "pandas",
    "scipy",
    "scikit-learn",
    "plotly",
    "streamlit",
    "pydantic",
)


def runtime_versions():
    """Verify the provenance metadata required by analysis exports is available."""
    from importlib.metadata import version

    return {name: version(name) for name in RUNTIME_PACKAGES}


def resource_root():
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / "resources"
    return Path(__file__).resolve().parents[1] / "tmp/desktop_build/resources"


def user_data_root():
    override = os.environ.get("MMA_DECISION_LAB_DATA_DIR")
    if override:
        return Path(override).resolve()
    return Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local")) / APP_NAME


def checked_relative_path(value):
    path = PurePosixPath(value)
    if not value or path.is_absolute() or ".." in path.parts or "\\" in value or ":" in value:
        raise ValueError("Invalid desktop resource path")
    return Path(*path.parts)


def verify_resources(source):
    source = Path(source).resolve()
    manifest = json.loads((source / "desktop_manifest.json").read_text(encoding="utf-8"))
    if manifest["version"] != VERSION:
        raise ValueError("Desktop resource version mismatch")
    for entry in manifest["files"]:
        relative = checked_relative_path(entry["path"])
        path = (source / relative).resolve()
        if not path.is_relative_to(source) or not path.is_file():
            raise ValueError("Desktop resource is missing or outside its bundle")
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError("Desktop resource integrity check failed: " + entry["path"])
    return manifest


def prepare_workspace(source=None, user_root=None):
    source = Path(source or resource_root()).resolve()
    user_root = Path(user_root or user_data_root()).resolve()
    versions = user_root / "versions"
    workspace = versions / VERSION
    manifest = verify_resources(source)
    marker = workspace / "desktop_manifest.json"
    if marker.is_file():
        previous = json.loads(marker.read_text(encoding="utf-8"))
        if previous != manifest:
            raise ValueError(
                "This desktop version has different resources; use a new release version"
            )
        return workspace
    versions.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".prepare-", dir=versions)).resolve()
    try:
        for entry in manifest["files"]:
            relative = checked_relative_path(entry["path"])
            destination = staging / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source / relative, destination)
        shutil.copy2(source / "desktop_manifest.json", staging / "desktop_manifest.json")
        try:
            staging.rename(workspace)
        except FileExistsError:
            if not marker.is_file() or json.loads(marker.read_text(encoding="utf-8")) != manifest:
                raise
        return workspace
    finally:
        # Only our own generated temporary folder may be recursively removed.
        if (
            staging.exists()
            and staging.parent == versions.resolve()
            and staging.name.startswith(".prepare-")
        ):
            shutil.rmtree(staging)


def available_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]
