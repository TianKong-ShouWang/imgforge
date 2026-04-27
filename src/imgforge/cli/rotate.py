from __future__ import annotations

import time
from pathlib import Path

import click

from imgforge.core.engine import process_batch
from imgforge.core.types import ProcessingJob, RotateParams


@click.command()
@click.option("-i", "--input", "input_dir", required=True, help="输入目录")
@click.option("-o", "--output", "output_dir", required=True, help="输出目录")
@click.option("-a", "--angle", type=float, required=True, help="旋转角度（度）")
@click.option("--expand/--no-expand", default=True, help="扩展画布以适应旋转后的图片")
@click.option("--auto-orient", is_flag=True, help="根据 EXIF 方向信息自动旋转")
@click.option("-q", "--quality", type=int, default=85, help="输出质量 (1-100)")
@click.option("-r", "--recursive", is_flag=True, help="递归处理子目录")
@click.option("-j", "--workers", type=int, default=1, help="并行工作进程数")
@click.option("--preserve-structure", is_flag=True, help="保留子目录结构")
@click.option("--overwrite/--no-overwrite", default=True, help="覆盖已有文件")
@click.option("--dry-run", is_flag=True, help="预览模式，不实际处理")
def rotate_cmd(input_dir, output_dir, angle, expand, auto_orient,
               quality, recursive, workers, preserve_structure, overwrite, dry_run):
    """旋转图片（指定角度或 EXIF 自适应）。"""
    job = ProcessingJob(
        input_dir=Path(input_dir), output_dir=Path(output_dir),
        operation="rotate",
        params=RotateParams(angle=angle, expand=expand, auto_orient=auto_orient),
        quality=quality, recursive=recursive,
        preserve_structure=preserve_structure, overwrite=overwrite,
        dry_run=dry_run, workers=workers,
    )

    if dry_run:
        click.echo(f"  [dry-run] rotate {angle}deg: {input_dir} -> {output_dir}")
    t0 = time.perf_counter()
    results = process_batch(job)
    from imgforge.utils.reporting import print_summary
    print_summary(results, time.perf_counter() - t0)
