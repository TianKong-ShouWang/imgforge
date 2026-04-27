from __future__ import annotations

import time
from pathlib import Path

import click

from imgforge.core.engine import process_batch
from imgforge.core.types import ConvertParams, ProcessingJob


@click.command()
@click.option("-i", "--input", "input_dir", required=True, help="输入目录")
@click.option("-o", "--output", "output_dir", required=True, help="输出目录")
@click.option(
    "-f", "--format", "fmt", type=click.Choice(["jpg", "jpeg", "png", "bmp", "webp", "tiff"]),
    required=True, help="目标格式"
)
@click.option("-q", "--quality", type=int, default=85, help="输出质量 (1-100)")
@click.option("--optimize/--no-optimize", default=True, help="优化文件大小")
@click.option("-r", "--recursive", is_flag=True, help="递归处理子目录")
@click.option("-j", "--workers", type=int, default=1, help="并行工作进程数")
@click.option("--preserve-structure", is_flag=True, help="保留子目录结构")
@click.option("--overwrite/--no-overwrite", default=True, help="覆盖已有文件")
@click.option("--dry-run", is_flag=True, help="预览模式，不实际处理")
def convert_cmd(input_dir, output_dir, fmt, quality, optimize,
                recursive, workers, preserve_structure, overwrite, dry_run):
    """转换图片格式。"""
    job = ProcessingJob(
        input_dir=Path(input_dir), output_dir=Path(output_dir),
        operation="convert",
        params=ConvertParams(format=fmt, quality=quality, optimize=optimize),
        quality=quality, recursive=recursive,
        preserve_structure=preserve_structure, overwrite=overwrite,
        dry_run=dry_run, workers=workers,
    )

    if dry_run:
        click.echo(f"  [dry-run] convert to {fmt}: {input_dir} -> {output_dir}")
    t0 = time.perf_counter()
    results = process_batch(job)
    from imgforge.utils.reporting import print_summary
    print_summary(results, time.perf_counter() - t0)
