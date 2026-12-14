# Copyright (C) 2025-2026 Advanced Micro Devices, Inc. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""The source viewer must find documented checkouts without editor metadata."""
from pathlib import Path

from aiedbg.debugui import schedule_debug_server as server


def test_finds_running_checkout_without_editor_metadata(monkeypatch):
    monkeypatch.delenv("AIEDBG_SRC", raising=False)
    monkeypatch.delenv("AIEHLC_AIEDBG_SRC", raising=False)
    monkeypatch.setattr(server, "_AIEDBG_PATHS_CACHE", None)
    root = Path(__file__).resolve().parents[2]
    assert server._aiedbg_paths()["src"] == str(root)


def test_documented_override_works_without_editor_metadata(tmp_path, monkeypatch):
    root = tmp_path / "aiedbg"
    for rel in ("pyproject.toml", "src/aiedbg/__init__.py", "docs/architecture.md"):
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("")
    monkeypatch.setenv("AIEDBG_SRC", str(root))
    monkeypatch.setattr(server, "_AIEDBG_PATHS_CACHE", None)
    assert server._aiedbg_paths()["src"] == str(root)


def test_rejects_unrelated_project_override(tmp_path, monkeypatch):
    (tmp_path / "pyproject.toml").write_text("")
    monkeypatch.setenv("AIEDBG_SRC", str(tmp_path))
    monkeypatch.delenv("AIEHLC_AIEDBG_SRC", raising=False)
    monkeypatch.setattr(server, "_AIEDBG_PATHS_CACHE", None)
    root = Path(__file__).resolve().parents[2]
    assert server._aiedbg_paths()["src"] == str(root)
