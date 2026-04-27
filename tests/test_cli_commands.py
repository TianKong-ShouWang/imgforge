"""所有子命令的 CLI 帮助测试。"""

from click.testing import CliRunner

from imgforge.cli.main import cli


def test_crop_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["crop", "--help"])
    assert result.exit_code == 0
    assert "--gravity" in result.output


def test_rotate_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["rotate", "--help"])
    assert result.exit_code == 0
    assert "--angle" in result.output


def test_watermark_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["watermark", "--help"])
    assert result.exit_code == 0
    assert "--text" in result.output


def test_convert_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["convert", "--help"])
    assert result.exit_code == 0
    assert "--format" in result.output


def test_compress_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["compress", "--help"])
    assert result.exit_code == 0
    assert "--quality" in result.output


def test_preset_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["preset", "--help"])
    assert result.exit_code == 0
    assert "--config" in result.output
