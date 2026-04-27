import os
import tempfile
from pathlib import Path

import pytest
from PIL import Image


@pytest.fixture
def temp_dir():
    """临时目录，测试结束后自动清理。"""
    with tempfile.TemporaryDirectory() as td:
        yield Path(td)


@pytest.fixture
def sample_image_rgb(temp_dir):
    """创建一张 400x300 的 RGB 测试图片。"""
    path = temp_dir / "test_rgb.png"
    img = Image.new("RGB", (400, 300), color=(255, 100, 50))
    img.save(path)
    return path


@pytest.fixture
def sample_image_rgba(temp_dir):
    """创建一张 400x300 的 RGBA 测试图片。"""
    path = temp_dir / "test_rgba.png"
    img = Image.new("RGBA", (400, 300), color=(255, 100, 50, 200))
    img.save(path)
    return path


@pytest.fixture
def sample_image_jpg(temp_dir):
    """创建一张 800x600 的 JPEG 测试图片。"""
    path = temp_dir / "test_photo.jpg"
    img = Image.new("RGB", (800, 600), color=(0, 128, 255))
    img.save(path, "JPEG")
    return path


@pytest.fixture
def sample_image_dir(temp_dir):
    """创建包含多张测试图片的目录。"""
    for i in range(3):
        img = Image.new("RGB", (200 + i * 10, 150 + i * 10), color=(i * 80, 100, 200))
        img.save(temp_dir / f"sample_{i}.png")
    # 加一个非图片文件
    (temp_dir / "readme.txt").write_text("hello")
    return temp_dir


@pytest.fixture
def output_dir(temp_dir):
    """输出目录。"""
    path = temp_dir / "output"
    path.mkdir()
    return path
