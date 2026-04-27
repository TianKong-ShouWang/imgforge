from __future__ import annotations

import time
from pathlib import Path

import click

from imgforge.core.engine import process_batch
from imgforge.core.types import Gravity, ProcessingJob, WatermarkParams


@click.command()
@click.option("-i", "--input", "input_dir", required=True, help="输入目录")
@click.option("-o", "--output", "output_dir", required=True, help="输出目录")
@click.option("--text", type=str, default="", help="水印文字")
@click.option("--image", "image_path", type=str, default="", help="水印图片路径")
@click.option(
    "--position", type=click.Choice(["top_left", "top_right", "bottom_left", "bottom_right", "center"]),
    default="bottom_right", help="水印位置"
)
@click.option("--opacity", type=float, default=0.5, help="水印透明度 (0.0-1.0)")
@click.option("--font-size", type=int, default=24, help="水印文字字号")
@click.option("-q", "--quality", type=int, default=85, help="输出质量 (1-100)")
@click.option("-r", "--recursive", is_flag=True, help="递归处理子目录")
@click.option("-j", "--workers", type=int, default=1, help="并行工作进程数")
@click.option("--preserve-structure", is_flag=True, help="保留子目录结构")
@click.option("--overwrite/--no-overwrite", default=True, help="覆盖已有文件")
@click.option("--dry-run", is_flag=True, help="预览模式，不实际处理")
def watermark_cmd(input_dir, output_dir, text, image_path, position, opacity, font_size,
                  quality, recursive, workers, preserve_structure, overwrite, dry_run):
    """添加文字或图片水印。"""
    if not text and not image_path:
        raise click.UsageError("必须指定 --text 或 --image 其中之一")

    job = ProcessingJob(
        input_dir=Path(input_dir), output_dir=Path(output_dir),
        operation="watermark",
        params=WatermarkParams(
            text=text, image_path=image_path,
            position=Gravity(position), opacity=opacity, font_size=font_size,
        ),
        quality=quality, recursive=recursive,
        preserve_structure=preserve_structure, overwrite=overwrite,
        dry_run=dry_run, workers=workers,
    )

    if dry_run:
        click.echo(f"  [dry-run] watermark: {input_dir} -> {output_dir}")
    t0 = time.perf_counter()
    results = process_batch(job)
    from imgforge.utils.reporting import print_summary
    print_summary(results, time.perf_counter() - t0)
