from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class ResizeConfig(BaseModel):
    type: Literal["resize"]
    width: int = Field(default=0, ge=0, description="目标宽度")
    height: int = Field(default=0, ge=0, description="目标高度")
    scale: float | None = Field(default=None, gt=0, description="缩放比例")
    keep_aspect: bool = Field(default=True, description="保持宽高比")
    filter: str = Field(default="LANCZOS", description="重采样算法")


class CropConfig(BaseModel):
    type: Literal["crop"]
    width: int = Field(default=0, ge=0, description="裁剪宽度")
    height: int = Field(default=0, ge=0, description="裁剪高度")
    left: int = Field(default=0, ge=0, description="左边界")
    top: int = Field(default=0, ge=0, description="上边界")
    right: int = Field(default=0, ge=0, description="右边界")
    bottom: int = Field(default=0, ge=0, description="下边界")
    gravity: str = Field(default="center", description="重心")


class RotateConfig(BaseModel):
    type: Literal["rotate"]
    angle: float = Field(default=0.0, description="旋转角度")
    expand: bool = Field(default=True, description="扩展画布")
    auto_orient: bool = Field(default=False, description="EXIF 自适应")


class WatermarkConfig(BaseModel):
    type: Literal["watermark"]
    text: str = Field(default="", description="水印文字")
    image_path: str = Field(default="", description="水印图片路径")
    position: str = Field(default="bottom_right", description="位置")
    opacity: float = Field(default=0.5, ge=0.0, le=1.0, description="透明度")
    font_size: int = Field(default=24, ge=1, description="字号")


class ConvertConfig(BaseModel):
    type: Literal["convert"]
    format: str = Field(default="jpg", description="目标格式")
    quality: int = Field(default=85, ge=1, le=100, description="质量")
    optimize: bool = Field(default=True, description="优化")


class CompressConfig(BaseModel):
    type: Literal["compress"]
    quality: int = Field(default=85, ge=1, le=100, description="质量")
    lossless: bool = Field(default=False, description="无损")
    strip_metadata: bool = Field(default=False, description="去除元数据")


OperationConfig = ResizeConfig | CropConfig | RotateConfig | WatermarkConfig | ConvertConfig | CompressConfig


class OutputConfig(BaseModel):
    directory: str = Field(default="./output", description="输出目录")
    format: str | None = Field(default=None, description="输出格式")
    quality: int = Field(default=85, ge=1, le=100, description="输出质量")
    overwrite: bool = Field(default=True, description="覆盖已有文件")


class PresetConfig(BaseModel):
    preset: _PresetMeta
    operations: list[OperationConfig] = Field(default_factory=list)
    output: OutputConfig = Field(default_factory=OutputConfig)


class _PresetMeta(BaseModel):
    name: str = Field(default="未命名预设")
    description: str = Field(default="")
