from __future__ import annotations

import logging

import click

from imgforge import __version__

logger = logging.getLogger(__name__)


def _version_callback(ctx, param, value):
    if not value or ctx.resilient_parsing:
        return
    click.echo(f"imgforge v{__version__}")
    ctx.exit()


@click.group()
@click.option("-v", "--verbose", is_flag=True, help="详细日志输出")
@click.option("-q", "--quiet", is_flag=True, help="仅输出错误")
@click.option("--log-file", type=str, default="", help="日志文件路径")
@click.option(
    "--version", is_flag=True, is_eager=True, expose_value=False,
    callback=_version_callback, help="显示版本信息",
)
@click.pass_context
def cli(ctx, verbose: bool, quiet: bool, log_file: str):
    """imgforge — 批量图片处理工具

    缩放、裁剪、旋转、水印、格式转换、压缩，一个命令搞定。
    """
    from imgforge.utils.logging import setup_logging

    setup_logging(verbose=verbose, quiet=quiet, log_file=log_file)
    ctx.ensure_object(dict)


# 注册所有子命令
from imgforge.cli.resize import resize_cmd
from imgforge.cli.crop import crop_cmd
from imgforge.cli.rotate import rotate_cmd
from imgforge.cli.watermark import watermark_cmd
from imgforge.cli.convert import convert_cmd
from imgforge.cli.compress import compress_cmd
from imgforge.cli.presets import preset_cmd

cli.add_command(resize_cmd)
cli.add_command(crop_cmd)
cli.add_command(rotate_cmd)
cli.add_command(watermark_cmd)
cli.add_command(convert_cmd)
cli.add_command(compress_cmd)
cli.add_command(preset_cmd)
