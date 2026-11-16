import hashlib
import json
import sys

import pytest

from desktop.runtime import (
    VERSION,
    checked_relative_path,
    prepare_workspace,
    user_data_root,
    verify_resources,
)


def seed(tmp_path):
    source = tmp_path / "bundle"
    source.mkdir()
    (source / "app").mkdir()
    (source / "app/main.py").write_bytes(b"example application")
    manifest = {
        "version": VERSION,
        "author": "Omar",
        "files": [
            {"path": "app/main.py", "sha256": hashlib.sha256(b"example application").hexdigest()}
        ],
    }
    (source / "desktop_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return source


@pytest.mark.parametrize(
    "value", ["../outside.txt", "/absolute", "C:/private.txt", "app\\file.txt", ""]
)
def test_resource_paths_cannot_escape_bundle(value):
    with pytest.raises(ValueError):
        checked_relative_path(value)


def test_integrity_check_detects_modified_packaged_resource(tmp_path):
    source = seed(tmp_path)
    (source / "app/main.py").write_bytes(b"changed")
    with pytest.raises(ValueError, match="integrity"):
        verify_resources(source)


def test_workspace_keeps_user_changes_and_separates_install_resources(tmp_path):
    source = seed(tmp_path)
    user = tmp_path / "user"
    workspace = prepare_workspace(source, user)
    assert workspace.parent.parent == user
    (workspace / "app/main.py").write_bytes(b"user-specific workspace content")
    assert prepare_workspace(source, user) == workspace
    assert (workspace / "app/main.py").read_bytes() == b"user-specific workspace content"
    assert (source / "app/main.py").read_bytes() == b"example application"


def test_same_version_cannot_silently_replace_resource_contract(tmp_path):
    source = seed(tmp_path)
    user = tmp_path / "user"
    prepare_workspace(source, user)
    marker = source / "desktop_manifest.json"
    manifest = json.loads(marker.read_text(encoding="utf-8"))
    manifest["author"] = "Different release"
    marker.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="new release version"):
        prepare_workspace(source, user)


def test_explicit_desktop_data_directory_keeps_test_profiles_isolated(tmp_path, monkeypatch):
    monkeypatch.setenv("MMA_DECISION_LAB_DATA_DIR", str(tmp_path / "isolated-profile"))
    assert user_data_root() == tmp_path / "isolated-profile"


def test_packaged_server_loads_production_configuration_before_start(tmp_path, monkeypatch):
    from streamlit import config
    from streamlit.web import bootstrap

    from desktop.launcher import serve

    calls = []
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", sys.path.copy())
    monkeypatch.setenv("MMA_DECISION_LAB_ROOT", str(tmp_path))
    monkeypatch.setenv("STREAMLIT_BROWSER_GATHER_USAGE_STATS", "false")
    monkeypatch.setattr(config, "_main_script_path", None)
    monkeypatch.setattr(
        bootstrap, "load_config_options", lambda options: calls.append(("config", options))
    )
    monkeypatch.setattr(bootstrap, "run", lambda *args: calls.append(("start", args)))
    serve(18502, tmp_path)
    assert [call[0] for call in calls] == ["config", "start"]
    options = calls[0][1]
    assert options["global.developmentMode"] is False
    assert options["server.port"] == 18502
    assert options["server.address"] == "127.0.0.1"
    assert options["server.fileWatcherType"] == "none"
