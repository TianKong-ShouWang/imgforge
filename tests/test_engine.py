from pathlib import Path

from imgforge.core.engine import process_batch
from imgforge.core.types import ProcessingJob, ResizeParams


def test_process_batch_resize(sample_image_dir, output_dir):
    job = ProcessingJob(
        input_dir=sample_image_dir,
        output_dir=output_dir,
        operation="resize",
        params=ResizeParams(width=100, height=100, keep_aspect=False),
    )
    results = process_batch(job)

    assert len(results) == 3
    assert all(r.success for r in results)
    # 输出目录应有 3 个文件
    files = list(output_dir.glob("*.png"))
    assert len(files) == 3


def test_process_batch_dry_run(sample_image_dir, output_dir):
    job = ProcessingJob(
        input_dir=sample_image_dir,
        output_dir=output_dir,
        operation="resize",
        params=ResizeParams(width=100, height=100),
        dry_run=True,
    )
    results = process_batch(job)
    assert len(results) == 0  # dry-run 返回空列表
