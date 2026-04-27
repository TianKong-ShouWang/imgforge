from click.testing import CliRunner

from imgforge.cli.main import cli


def test_cli_version():
    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "imgforge" in result.output


def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "resize" in result.output
    assert "imgforge" in result.output


def test_resize_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["resize", "--help"])
    assert result.exit_code == 0
    assert "--input" in result.output
    assert "--output" in result.output
    assert "--width" in result.output
    assert "--height" in result.output


def test_resize_missing_required():
    runner = CliRunner()
    result = runner.invoke(cli, ["resize"])
    assert result.exit_code != 0  # 缺少必需参数


def test_resize_basic(tmp_path):
    """端到端测试：用 CLI 缩放一张图片。"""
    from PIL import Image

    input_dir = tmp_path / "input"
    input_dir.mkdir()
    output_dir = tmp_path / "output"
    output_dir.mkdir()

    # 创建测试图片
    img = Image.new("RGB", (400, 300), color=(100, 200, 50))
    img.save(input_dir / "photo.png")

    runner = CliRunner()
    result = runner.invoke(cli, [
        "resize",
        "-i", str(input_dir),
        "-o", str(output_dir),
        "-W", "200",
        "-H", "150",
    ])
    assert result.exit_code == 0
    assert "OK" in result.output
    assert "成功: 1" in result.output


def test_resize_dry_run(tmp_path):
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    output_dir = tmp_path / "output"
    output_dir.mkdir()

    from PIL import Image
    img = Image.new("RGB", (100, 100), color="red")
    img.save(input_dir / "test.jpg")

    runner = CliRunner()
    result = runner.invoke(cli, [
        "resize",
        "-i", str(input_dir),
        "-o", str(output_dir),
        "-W", "50",
        "-H", "50",
        "--dry-run",
    ])
    assert result.exit_code == 0
    assert "dry-run" in result.output
