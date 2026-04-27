import os
from pathlib import Path

import click


def validate_directory(ctx, param, value: str) -> Path:
    """校验目录存在且可读。"""
    if not value:
        raise click.BadParameter("目录路径不能为空")
    path = Path(os.path.normpath(value))
    if not path.is_dir():
        raise click.BadParameter(f"目录不存在: {path}")
    return path.resolve()


def validate_output_directory(value: str) -> Path:
    """校验输出目录，不存在则自动创建。"""
    path = Path(os.path.normpath(value))
    path.mkdir(parents=True, exist_ok=True)
    return path.resolve()


def validate_dimensions(value: str) -> tuple[int, int]:
    """解析 '宽 高' 或 '宽x高' 格式。"""
    value = value.replace("×", "x").replace(",", " ").replace("x", " ")
    parts = value.split()
    if len(parts) != 2:
        raise click.BadParameter(f"格式错误，应为 '宽 高'，实际: {value}")
    try:
        w, h = int(parts[0]), int(parts[1])
    except ValueError:
        raise click.BadParameter(f"尺寸必须为整数，实际: {value}")
    if w <= 0 or h <= 0:
        raise click.BadParameter("尺寸必须大于 0")
    return w, h


def validate_quality(ctx, param, value: int) -> int:
    """校验质量参数 1-100。"""
    if value < 1 or value > 100:
        raise click.BadParameter("质量必须在 1-100 之间")
    return value
