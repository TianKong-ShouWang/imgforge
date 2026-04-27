from __future__ import annotations

import logging
from pathlib import Path

from PIL import Image

from imgforge.core.formats import SUPPORTED_EXTENSIONS, get_save_params
from imgforge.core.operations import (
    resize_image,
    crop_image,
    rotate_image,
    apply_watermark,
    convert_format,
    compress_image,
)
from imgforge.core.types import (
    ProcessingJob,
    ProcessingResult,
    ResizeParams,
    CropParams,
    RotateParams,
    WatermarkParams,
    ConvertParams,
    CompressParams,
)

logger = logging.getLogger(__name__)

OPERATION_MAP = {
    "resize": resize_image,
    "crop": crop_image,
    "rotate": rotate_image,
    "watermark": apply_watermark,
    "convert": convert_format,
    "compress": compress_image,
}


def process_batch(job: ProcessingJob) -> list[ProcessingResult]:
    """主编排器：遍历文件、执行操作、收集结果。"""
    files = _collect_files(job.input_dir, job.recursive)

    if job.dry_run:
        for f in files:
            print(f"  [dry-run] {f.name}")
        print(f"\n  共 {len(files)} 个文件")
        return []

    results: list[ProcessingResult] = []

    for filepath in files:
        result = _process_single(filepath, job)
        results.append(result)
        if result.success:
            logger.info("OK  %s", result.filename)
        else:
            logger.warning("FAIL  %s — %s", result.filename, result.error)

    return results


def _process_single(filepath: Path, job: ProcessingJob) -> ProcessingResult:
    try:
        with Image.open(filepath) as img:
            original_size = f"{img.size[0]}x{img.size[1]}"

            op_func = OPERATION_MAP.get(job.operation)
            if op_func is None:
                return ProcessingResult(
                    filename=filepath.name,
                    success=False,
                    error=f"未知操作: {job.operation}",
                )

            processed = op_func(img, job.params)

            w, h = processed.size
            result_size = f"{w}x{h}"

            output_path = _output_path(filepath, job.output_dir, job.preserve_structure, job)

            save_params = get_save_params(filepath.suffix, job.quality)
            if isinstance(job.params, ConvertParams) and job.params.format:
                fmt = job.params.format.upper()
                save_params = get_save_params(f".{job.params.format}", job.quality)
                if "." in output_path.suffix:
                    output_path = output_path.with_suffix(f".{job.params.format}")

            if isinstance(job.params, CompressParams) and job.params.lossless:
                save_params = {"optimize": True}
            if isinstance(job.params, CompressParams) and job.params.strip_metadata:
                image_format = _pillow_format(filepath.suffix) or processed.format or "PNG"
                processed.save(output_path, format=image_format, **save_params)
            else:
                processed.save(output_path, **save_params)

            return ProcessingResult(
                filename=filepath.name,
                success=True,
                original_size=original_size,
                result_size=result_size,
            )

    except Image.UnidentifiedImageError:
        return ProcessingResult(filename=filepath.name, success=False, error="无法识别的图片格式")
    except OSError as e:
        return ProcessingResult(filename=filepath.name, success=False, error=str(e))
    except Exception as e:
        logger.exception("处理文件时出错: %s", filepath.name)
        return ProcessingResult(filename=filepath.name, success=False, error=str(e))


def _collect_files(input_dir: Path, recursive: bool) -> list[Path]:
    """收集所有支持的图片文件。"""
    files: list[Path] = []
    iterator = input_dir.rglob("*") if recursive else input_dir.glob("*")
    for p in iterator:
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS:
            files.append(p)
    return files


def _output_path(
    input_file: Path, output_dir: Path, preserve_structure: bool, job: ProcessingJob
) -> Path:
    if preserve_structure:
        relative = input_file.relative_to(job.input_dir)
        target = output_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        return target
    else:
        output_dir.mkdir(parents=True, exist_ok=True)
        return output_dir / input_file.name


def _pillow_format(suffix: str) -> str:
    """将文件后缀映射到 Pillow 格式名。"""
    from imgforge.core.formats import EXTENSION_TO_FORMAT
    return EXTENSION_TO_FORMAT.get(suffix.lower(), suffix.lstrip(".").upper())
