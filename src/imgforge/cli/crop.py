from __future__ import annotations

import time
from pathlib import Path

import click

from imgforge.core.engine import process_batch
from imgforge.core.types import CropParams, Gravity, ProcessingJob


@click.command()
@click.option("-i", "--input", "input_dir", required=True, help="输入目录")
@click.option("-o", "--output", "output_dir", required=True, help="输出目录")
@click.option("-W", "--width", type=int, default=0, help="裁剪宽度（像素）")
@click.option("-H", "--height", type=int, default=0, help="裁剪高度（像素）")
@click.option(
    "--gravity", type=click.Choice(["top_left", "top_right", "bottom_left", "bottom_right", "center"]),
    default="center", help="裁剪重心位置"
)
@click.option("--left", type=int, default=0, help="绝对坐标左边界")
@click.option("--top", type=int, default=0, help="绝对坐标上边界")
@click.option("--right", type=int, default=0, help="绝对坐标右边界")
@click.option("--bottom", type=int, default=0, help="绝对坐标下边界")
@click.option("-q", "--quality", type=int, default=85, help="输出质量 (1-100)")
@click.option("-r", "--recursive", is_flag=True, help="递归处理子目录")
@click.option("-j", "--workers", type=int, default=1, help="并行工作进程数")
@click.option("--preserve-structure", is_flag=True, help="保留子目录结构")
@click.option("--overwrite/--no-overwrite", default=True, help="覆盖已有文件")
@click.option("--dry-run", is_flag=True, help="预览模式，不实际处理")
def crop_cmd(input_dir, output_dir, width, height, gravity, left, top, right, bottom,
             quality, recursive, workers, preserve_structure, overwrite, dry_run):
    """裁剪图片（重心模式或绝对坐标模式）。"""
    job = ProcessingJob(
        input_dir=Path(input_dir), output_dir=Path(output_dir),
        operation="crop",
        params=CropParams(
            width=width, height=height,
            left=left, top=top, right=right, bottom=bottom,
            gravity=Gravity(gravity),
        ),
        quality=quality, recursive=recursive,
        preserve_structure=preserve_structure, overwrite=overwrite,
        dry_run=dry_run, workers=workers,
    )

    if dry_run:
        click.echo(f"  [dry-run] crop: {input_dir} -> {output_dir}")
    t0 = time.perf_counter()
    results = process_batch(job)
    from imgforge.utils.reporting import print_summary
    print_summary(results, time.perf_counter() - t0)
