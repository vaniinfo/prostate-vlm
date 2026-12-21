from __future__ import annotations

from pathlib import Path

import pytest

from prostate_vlm.utils.config import (
    ConfigError,
    apply_overrides,
    config_hash,
    deep_merge,
    load_config,
    save_config,
)


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_deep_merge_nested_and_does_not_mutate() -> None:
    base = {"a": {"b": 1, "c": [1, 2]}, "d": 1}
    out = deep_merge(base, {"a": {"b": 2, "c": [3]}, "e": 5})
    assert out == {"a": {"b": 2, "c": [3]}, "d": 1, "e": 5}
    assert base == {"a": {"b": 1, "c": [1, 2]}, "d": 1}


def test_base_inheritance_relative_to_child(tmp_path: Path) -> None:
    write(tmp_path / "base.yaml", "seed: 1\nmodel: {dim: 128, name: base}\n")
    child = write(tmp_path / "exp" / "child.yaml", "_base_: ../base.yaml\nmodel: {dim: 256}\n")
    cfg = load_config(child)
    assert cfg == {"seed": 1, "model": {"dim": 256, "name": "base"}}


def test_multiple_bases_later_wins(tmp_path: Path) -> None:
    write(tmp_path / "a.yaml", "x: 1\ny: 1\n")
    write(tmp_path / "b.yaml", "y: 2\n")
    child = write(tmp_path / "c.yaml", "_base_: [a.yaml, b.yaml]\n")
    assert load_config(child) == {"x": 1, "y": 2}


def test_circular_base_detected(tmp_path: Path) -> None:
    write(tmp_path / "a.yaml", "_base_: b.yaml\n")
    write(tmp_path / "b.yaml", "_base_: a.yaml\n")
    with pytest.raises(ConfigError, match="Circular"):
        load_config(tmp_path / "a.yaml")


def test_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="not found"):
        load_config(tmp_path / "nope.yaml")


def test_overrides_are_typed_and_create_keys() -> None:
    cfg = apply_overrides(
        {"training": {"lr": 0.1}},
        ["training.lr=3e-4", "training.amp=true", "new.list=[1, 2]", "name=abc"],
    )
    assert cfg["training"] == {"lr": 3e-4, "amp": True}
    assert cfg["new"] == {"list": [1, 2]}
    assert cfg["name"] == "abc"


def test_scientific_notation_parsed_as_float(tmp_path: Path) -> None:
    path = write(tmp_path / "c.yaml", "lr: 1e-4\nwd: 5.0e-2\nbig: 1E6\nname: 1e-4x\n")
    cfg = load_config(path)
    assert cfg["lr"] == pytest.approx(1e-4) and isinstance(cfg["lr"], float)
    assert cfg["wd"] == pytest.approx(0.05)
    assert cfg["big"] == pytest.approx(1e6)
    assert cfg["name"] == "1e-4x"


def test_override_into_scalar_rejected() -> None:
    with pytest.raises(ConfigError):
        apply_overrides({"a": 1}, ["a.b=2"])
    with pytest.raises(ConfigError):
        apply_overrides({}, ["no_equals_sign"])


def test_env_interpolation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = write(tmp_path / "c.yaml", "a: ${env:PVLM_TEST_A}\nb: x/${env:PVLM_TEST_B,dflt}/y\n")
    monkeypatch.setenv("PVLM_TEST_A", "hello")
    monkeypatch.delenv("PVLM_TEST_B", raising=False)
    assert load_config(path) == {"a": "hello", "b": "x/dflt/y"}


def test_env_missing_without_default_raises(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("PVLM_TEST_MISSING", raising=False)
    path = write(tmp_path / "c.yaml", "a: ${env:PVLM_TEST_MISSING}\n")
    with pytest.raises(ConfigError, match="PVLM_TEST_MISSING"):
        load_config(path)


def test_hash_is_order_independent_and_sensitive() -> None:
    assert config_hash({"a": 1, "b": {"c": 2}}) == config_hash({"b": {"c": 2}, "a": 1})
    assert config_hash({"a": 1}) != config_hash({"a": 2})


def test_save_load_roundtrip(tmp_path: Path) -> None:
    cfg = {"seed": 3, "model": {"name": "x", "dims": [1, 2]}}
    path = save_config(cfg, tmp_path / "out" / "cfg.yaml")
    assert load_config(path) == cfg


def test_repo_base_config_parses(repo_root: Path) -> None:
    cfg = load_config(repo_root / "configs" / "base.yaml")
    assert isinstance(cfg["seed"], int)
    assert {"data_root", "output_root"} <= set(cfg["paths"])
