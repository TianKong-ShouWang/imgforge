from __future__ import annotations

from pathlib import Path

import sys

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib

from imgforge.config.schema import PresetConfig


def load_preset(path: str | Path) -> PresetConfig:
    """从 TOML 文件加载预设配置，用 Pydantic 校验。"""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"预设文件不存在: {path}")

    raw = tomllib.loads(path.read_text(encoding="utf-8"))
    return PresetConfig.model_validate(raw)


def list_builtin_presets() -> list[str]:
    """列出内置预设文件。"""
    presets_dir = Path(__file__).resolve().parent.parent.parent.parent / "presets"
    if not presets_dir.is_dir():
        return []
    return sorted(str(p.name) for p in presets_dir.glob("*.toml"))
