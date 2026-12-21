"""YAML configuration loading with inheritance, CLI overrides and env interpolation.

Design (kept intentionally small instead of adopting Hydra/OmegaConf):

* ``_base_``: a config may name one or more parent files (paths relative to the
  child file). Parents are merged first, the child overrides them.
* Overrides: ``"training.lr=3e-4"`` style strings, values parsed as YAML so
  numbers/bools/lists keep their types.
* Environment interpolation: string values may contain ``${env:NAME}`` or
  ``${env:NAME,default}``. A missing variable without a default is an error,
  so paths and credentials are never silently hardcoded.

The resolved config is a plain ``dict`` and can be hashed deterministically for
experiment identification.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

import yaml

BASE_KEY = "_base_"
_ENV_PATTERN = re.compile(r"\$\{env:([A-Za-z_][A-Za-z0-9_]*)(?:,([^}]*))?\}")


class _ConfigLoader(yaml.SafeLoader):
    """SafeLoader that also parses ``1e-4``-style floats.

    PyYAML implements YAML 1.1, where ``1e-4`` (no dot) resolves to a *string*,
    a common source of silent hyperparameter bugs.
    """


_ConfigLoader.add_implicit_resolver(
    "tag:yaml.org,2002:float",
    re.compile(r"^[-+]?(?:[0-9][0-9_]*)(?:\.[0-9_]*)?[eE][-+]?[0-9]+$"),
    list("-+0123456789"),
)


def _yaml_load(text: str) -> Any:
    return yaml.load(text, Loader=_ConfigLoader)  # noqa: S506 - SafeLoader subclass


class ConfigError(ValueError):
    """Raised for malformed configuration files, overrides or interpolations."""


def deep_merge(base: Mapping[str, Any], override: Mapping[str, Any]) -> dict[str, Any]:
    """Recursively merge ``override`` into a copy of ``base``.

    Nested mappings are merged; any other value (including lists) in
    ``override`` replaces the value in ``base``.
    """
    result: dict[str, Any] = copy.deepcopy(dict(base))
    for key, value in override.items():
        if isinstance(value, Mapping) and isinstance(result.get(key), Mapping):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def _read_yaml(path: Path) -> dict[str, Any]:
    data = _yaml_load(path.read_text(encoding="utf-8"))
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ConfigError(f"Top level of {path} must be a mapping, got {type(data).__name__}")
    return data


def _load_with_bases(path: Path, _stack: tuple[Path, ...] = ()) -> dict[str, Any]:
    path = path.resolve()
    if path in _stack:
        chain = " -> ".join(str(p) for p in (*_stack, path))
        raise ConfigError(f"Circular _base_ inheritance: {chain}")
    if not path.is_file():
        raise ConfigError(f"Config file not found: {path}")

    raw = _read_yaml(path)
    bases = raw.pop(BASE_KEY, [])
    if isinstance(bases, str):
        bases = [bases]
    if not isinstance(bases, list):
        raise ConfigError(f"{BASE_KEY} in {path} must be a string or list of strings")

    merged: dict[str, Any] = {}
    for base in bases:
        merged = deep_merge(merged, _load_with_bases(path.parent / base, (*_stack, path)))
    return deep_merge(merged, raw)


def apply_overrides(config: Mapping[str, Any], overrides: Iterable[str]) -> dict[str, Any]:
    """Apply ``dotted.key=value`` overrides. Values are parsed as YAML scalars/lists."""
    result = copy.deepcopy(dict(config))
    for item in overrides:
        if "=" not in item:
            raise ConfigError(f"Override must look like 'a.b=value', got {item!r}")
        dotted, raw_value = item.split("=", 1)
        keys = [k for k in dotted.strip().split(".") if k]
        if not keys:
            raise ConfigError(f"Empty key in override {item!r}")
        value = _yaml_load(raw_value) if raw_value.strip() else None
        node = result
        for key in keys[:-1]:
            child = node.get(key)
            if child is None:
                child = node[key] = {}
            elif not isinstance(child, dict):
                raise ConfigError(f"Cannot override {dotted!r}: {key!r} is not a mapping")
            node = child
        node[keys[-1]] = value
    return result


def _interpolate_str(value: str) -> str:
    def replace(match: re.Match[str]) -> str:
        name, default = match.group(1), match.group(2)
        env_value = os.environ.get(name)
        if env_value is not None and env_value != "":
            return env_value
        if default is not None:
            return default
        raise ConfigError(f"Environment variable {name!r} is not set and has no default")

    return _ENV_PATTERN.sub(replace, value)


def interpolate_env(node: Any) -> Any:
    """Recursively resolve ``${env:NAME[,default]}`` in string values."""
    if isinstance(node, dict):
        return {k: interpolate_env(v) for k, v in node.items()}
    if isinstance(node, list):
        return [interpolate_env(v) for v in node]
    if isinstance(node, str):
        return _interpolate_str(node)
    return node


def load_config(path: str | Path, overrides: Iterable[str] | None = None) -> dict[str, Any]:
    """Load a YAML config, resolving ``_base_`` inheritance, overrides and env vars.

    Overrides are applied before environment interpolation, so an override may
    itself contain ``${env:...}``.
    """
    config = _load_with_bases(Path(path))
    if overrides:
        config = apply_overrides(config, overrides)
    return interpolate_env(config)


def save_config(config: Mapping[str, Any], path: str | Path) -> Path:
    """Write a resolved config to YAML (key order preserved)."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        yaml.safe_dump(dict(config), fh, sort_keys=False, allow_unicode=True)
    return out


def config_hash(config: Mapping[str, Any], length: int = 12) -> str:
    """Deterministic hash of a config, independent of key order."""
    canonical = json.dumps(config, sort_keys=True, default=str, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:length]
