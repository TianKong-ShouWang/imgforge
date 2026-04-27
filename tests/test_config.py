"""配置加载与校验测试。"""

import tempfile
from pathlib import Path

from imgforge.config.schema import PresetConfig


def test_load_minimal_preset():
    """最小合法 TOML 配置应可正确加载。"""
    toml_content = """
[preset]
name = "test"

[output]
directory = "./out"
"""
    config = PresetConfig.model_validate(__import__("tomllib").loads(toml_content))
    assert config.preset.name == "test"
    assert config.output.directory == "./out"


def test_load_full_pipeline():
    """完整流水线配置应可正确加载。"""
    toml_content = """
[preset]
name = "完整测试"
description = "缩放 + 转换"

[output]
directory = "./output"
format = "jpg"
quality = 85

[[operations]]
type = "resize"
width = 800
height = 600
keep_aspect = true

[[operations]]
type = "convert"
format = "jpg"
quality = 90
"""
    config = PresetConfig.model_validate(__import__("tomllib").loads(toml_content))
    assert len(config.operations) == 2
    assert config.operations[0].type == "resize"
    assert config.operations[0].width == 800
    assert config.operations[1].type == "convert"
    assert config.operations[1].format == "jpg"


def test_load_watermark_preset():
    """水印预设应可正确加载。"""
    toml_content = """
[preset]
name = "watermark test"

[output]
directory = "./out"

[[operations]]
type = "watermark"
text = "(c) 2026"
position = "bottom_right"
opacity = 0.5
font_size = 24
"""
    config = PresetConfig.model_validate(__import__("tomllib").loads(toml_content))
    assert config.operations[0].type == "watermark"
    assert config.operations[0].text == "(c) 2026"


def test_invalid_operation():
    """无效操作类型应抛出校验错误。"""
    toml_content = """
[preset]
name = "bad"

[output]
directory = "./out"

[[operations]]
type = "invalid_op"
"""
    from pydantic import ValidationError
    try:
        PresetConfig.model_validate(__import__("tomllib").loads(toml_content))
        assert False, "应抛出 ValidationError"
    except ValidationError:
        pass
