from __future__ import annotations

import time
from pathlib import Path

import click

from imgforge.core.engine import process_batch
from imgforge.core.types import FilterMode, ProcessingJob, ResizeParams


@click.command()
@click.option("-i", "--input", "input_dir", required=True, help="输入目录")
@click.option("-o", "--output", "output_dir", required=True, help="输出目录")
@click.option("-W", "--width", type=int, required=True, help="目标宽度（像素）")
@click.option("-H", "--height", type=int, required=True, help="目标高度（像素）")
@click.option("--keep-aspect/--no-keep-aspect", default=True, help="保持宽高比")
@click.option("--filter", "filter_mode", type=click.Choice(
    ["LANCZOS", "BICUBIC", "BILINEAR", "NEAREST", "HAMMING", "BOX"]
), default="LANCZOS", help="重采样算法")
@click.option("-q", "--quality", type=int, default=85, help="输出质量 (1-100)")
@click.option("-r", "--recursive", is_flag=True, help="递归处理子目录")
@click.option("-j", "--workers", type=int, default=1, help="并行工作进程数")
@click.option("--preserve-structure", is_flag=True, help="保留子目录结构")
@click.option("--overwrite/--no-overwrite", default=True, help="覆盖已有文件")
@click.option("--dry-run", is_flag=True, help="预览模式，不实际处理")
def resize_cmd(input_dir, output_dir, width, height, keep_aspect, filter_mode,
               quality, recursive, workers, preserve_structure, overwrite, dry_run):
    """缩放图片到目标尺寸。"""
    job = ProcessingJob(
        input_dir=Path(input_dir), output_dir=Path(output_dir),
        operation="resize",
        params=ResizeParams(
            width=width, height=height,
            keep_aspect=keep_aspect,
            filter=FilterMode(filter_mode),
        ),
        quality=quality, recursive=recursive,
        preserve_structure=preserve_structure, overwrite=overwrite,
        dry_run=dry_run, workers=workers,
    )

    if dry_run:
        click.echo(f"  [dry-run] resize {width}x{height}: {input_dir} -> {output_dir}")

    t0 = time.perf_counter()
    results = process_batch(job)
    from imgforge.utils.reporting import print_summary
    print_summary(results, time.perf_counter() - t0)
