"""额外操作测试：convert, compress, watermark。"""

from pathlib import Path

from PIL import Image

from imgforge.core.operations import convert_format, compress_image, apply_watermark
from imgforge.core.types import ConvertParams, CompressParams, WatermarkParams, Gravity


def test_convert_rgba_to_jpg():
    """RGBA 转 JPEG 时自动添加白底。"""
    img = Image.new("RGBA", (100, 100), color=(255, 0, 0, 128))
    params = ConvertParams(format="jpg", quality=85)
    result = convert_format(img, params)
    assert result.mode == "RGB"
    assert result.size == (100, 100)


def test_convert_png_to_png():
    """PNG 转 PNG 保持不变。"""
    img = Image.new("RGB", (100, 100), color="blue")
    params = ConvertParams(format="png", quality=85)
    result = convert_format(img, params)
    assert result.mode == "RGB"
    assert result.size == (100, 100)


def test_compress_strip_metadata():
    """压缩时去除元数据。"""
    img = Image.new("RGB", (50, 50), color="green")
    params = CompressParams(strip_metadata=True)
    result = compress_image(img, params)
    assert result.size == (50, 50)


def test_compress_default():
    """默认压缩不影响图片。"""
    img = Image.new("RGB", (50, 50), color="red")
    params = CompressParams()
    result = compress_image(img, params)
    assert result.size == (50, 50)


def test_watermark_text(tmp_path):
    """文字水印测试。"""
    img = Image.new("RGBA", (200, 200), color=(100, 100, 200, 255))
    params = WatermarkParams(text="TEST", position=Gravity.BOTTOM_RIGHT, opacity=0.8, font_size=20)
    result = apply_watermark(img, params)
    assert result.mode == "RGBA"
    assert result.size == (200, 200)
