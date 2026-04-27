from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


class FilterMode(str, Enum):
    LANCZOS = "LANCZOS"
    BICUBIC = "BICUBIC"
    BILINEAR = "BILINEAR"
    NEAREST = "NEAREST"
    HAMMING = "HAMMING"
    BOX = "BOX"


class Gravity(str, Enum):
    TOP_LEFT = "top_left"
    TOP_RIGHT = "top_right"
    BOTTOM_LEFT = "bottom_left"
    BOTTOM_RIGHT = "bottom_right"
    CENTER = "center"


@dataclass(frozen=True)
class ResizeParams:
    width: int = 0
    height: int = 0
    scale: float | None = None
    keep_aspect: bool = True
    filter: FilterMode = FilterMode.LANCZOS


@dataclass(frozen=True)
class CropParams:
    left: int = 0
    top: int = 0
    right: int = 0
    bottom: int = 0
    width: int = 0
    height: int = 0
    gravity: Gravity = Gravity.CENTER


@dataclass(frozen=True)
class RotateParams:
    angle: float = 0.0
    expand: bool = True
    auto_orient: bool = False


@dataclass(frozen=True)
class WatermarkParams:
    text: str = ""
    image_path: str = ""
    position: Gravity = Gravity.BOTTOM_RIGHT
    opacity: float = 0.5
    font_size: int = 24


@dataclass(frozen=True)
class ConvertParams:
    format: str = "jpg"
    quality: int = 85
    optimize: bool = True


@dataclass(frozen=True)
class CompressParams:
    quality: int = 85
    lossless: bool = False
    strip_metadata: bool = False


@dataclass(frozen=True)
class ProcessingJob:
    input_dir: Path
    output_dir: Path
    operation: str
    params: ResizeParams | CropParams | RotateParams | WatermarkParams | ConvertParams | CompressParams
    quality: int = 85
    recursive: bool = False
    preserve_structure: bool = False
    overwrite: bool = True
    dry_run: bool = False
    workers: int = 1


@dataclass
class ProcessingResult:
    filename: str
    success: bool
    original_size: str = ""
    result_size: str = ""
    error: str = ""
