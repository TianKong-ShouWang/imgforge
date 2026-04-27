from __future__ import annotations

import time
from pathlib import Path

import click

from imgforge.core.engine import process_batch
from imgforge.core.types import CompressParams, ProcessingJob


@click.command()
@click.option("-i", "--input", "input_dir", required=True, help="输入目录")
@click.option("-o", "--output", "output_dir", required=True, help="输出目录")
@click.option("-q", "--quality", type=int, default=85, help="压缩质量 (1-100)")
@click.option("--lossless", is_flag=True, help="无损压缩（仅优化不重新编码）")
@click.option("--strip-metadata", is_flag=True, help="移除图片元数据")
@click.option("-r", "--recursive", is_flag=True, help="递归处理子目录")
@click.option("-j", "--workers", type=int, default=1, help="并行工作进程数")
@click.option("--preserve-structure", is_flag=True, help="保留子目录结构")
@click.option("--overwrite/--no-overwrite", default=True, help="覆盖已有文件")
@click.option("--dry-run", is_flag=True, help="预览模式，不实际处理")
def compress_cmd(input_dir, output_dir, quality, lossless, strip_metadata,
                 recursive, workers, preserve_structure, overwrite, dry_run):
    """压缩图片（优化文件大小）。"""
    job = ProcessingJob(
        input_dir=Path(input_dir), output_dir=Path(output_dir),
        operation="compress",
        params=CompressParams(quality=quality, lossless=lossless, strip_metadata=strip_metadata),
        quality=quality, recursive=recursive,
        preserve_structure=preserve_structure, overwrite=overwrite,
        dry_run=dry_run, workers=workers,
    )

    if dry_run:
        click.echo(f"  [dry-run] compress q={quality}: {input_dir} -> {output_dir}")
    t0 = time.perf_counter()
    results = process_batch(job)
    from imgforge.utils.reporting import print_summary
    print_summary(results, time.perf_counter() - t0)
