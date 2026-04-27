from __future__ import annotations

import time
from pathlib import Path

import click

from imgforge.config.loader import load_preset, list_builtin_presets
from imgforge.core.engine import process_batch
from imgforge.core.types import (
    CompressParams,
    ConvertParams,
    CropParams,
    FilterMode,
    Gravity,
    ProcessingJob,
    ResizeParams,
    RotateParams,
    WatermarkParams,
)


def _build_params(op):
    """将 Pydantic 模型中的操作配置转为核心类型。"""
    t = op.type
    if t == "resize":
        return ResizeParams(
            width=op.width, height=op.height, scale=op.scale,
            keep_aspect=op.keep_aspect, filter=FilterMode(op.filter),
        )
    if t == "crop":
        return CropParams(
            width=op.width, height=op.height, left=op.left,
            top=op.top, right=op.right, bottom=op.bottom,
            gravity=Gravity(op.gravity),
        )
    if t == "rotate":
        return RotateParams(angle=op.angle, expand=op.expand, auto_orient=op.auto_orient)
    if t == "watermark":
        return WatermarkParams(
            text=op.text, image_path=op.image_path,
            position=Gravity(op.position), opacity=op.opacity, font_size=op.font_size,
        )
    if t == "convert":
        return ConvertParams(format=op.format, quality=op.quality, optimize=op.optimize)
    if t == "compress":
        return CompressParams(quality=op.quality, lossless=op.lossless, strip_metadata=op.strip_metadata)


@click.command()
@click.option("-c", "--config", "config_path", type=str, required=True, help="TOML 预设文件路径")
@click.option("-i", "--input", "input_dir", type=str, required=True, help="输入目录")
@click.option("--list", "list_presets", is_flag=True, help="列出内置预设")
@click.option("-j", "--workers", type=int, default=1, help="并行工作进程数")
@click.option("--dry-run", is_flag=True, help="预览模式，不实际处理")
def preset_cmd(config_path, input_dir, list_presets, workers, dry_run):
    """从 TOML 预设文件运行批量处理流水线。"""
    if list_presets:
        click.echo("内置预设:")
        for name in list_builtin_presets():
            click.echo(f"  {name}")
        return

    preset = load_preset(config_path)
    click.echo(f"预设: {preset.preset.name}")
    click.echo(f"说明: {preset.preset.description}")

    output_dir = Path(preset.output.directory)
    output_dir.mkdir(parents=True, exist_ok=True)

    input_path = Path(input_dir)
    all_files = []

    for op_config in preset.operations:
        params = _build_params(op_config)
        click.echo(f"\n  执行: {op_config.type}")

        job = ProcessingJob(
            input_dir=input_path, output_dir=output_dir,
            operation=op_config.type, params=params,
            quality=getattr(op_config, "quality", preset.output.quality),
            workers=workers, dry_run=dry_run,
        )

        t0 = time.perf_counter()
        results = process_batch(job)
        elapsed = time.perf_counter() - t0

        from imgforge.utils.reporting import print_summary
        print_summary(results, elapsed)
        all_files.extend(results)

    # 如果配置了输出格式，最后转换
    if preset.output.format:
        click.echo(f"\n  最终输出格式: {preset.output.format}")
