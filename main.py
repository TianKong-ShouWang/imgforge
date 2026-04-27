#!/usr/bin/env python3
"""智能图片批量处理工具 — 缩放、裁剪、旋转、水印、格式转换、压缩优化。"""

import os
import sys
import time
from pathlib import Path
from PIL import Image
from PIL.Image import Resampling

try:
    import pyfiglet
    _HAS_PYFIGLET = True
except ImportError:
    _HAS_PYFIGLET = False

try:
    from rich.console import Console
    from rich.table import Table
    from rich.prompt import Prompt, Confirm, IntPrompt
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn, TimeElapsedColumn
    from rich import box
    _HAS_RICH = True
except ImportError:
    _HAS_RICH = False


# ── 图片处理引擎 ──────────────────────────────────────────────

SUPPORTED_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tiff", ".tif"}

FORMAT_MAP = {
    ".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG",
    ".bmp": "BMP", ".webp": "WEBP", ".tiff": "TIFF", ".tif": "TIFF",
}


def get_save_params(suffix: str, quality: int = 85) -> dict:
    fmt = FORMAT_MAP.get(suffix.lower(), "PNG")
    if fmt == "JPEG":
        return {"quality": quality, "optimize": True}
    if fmt == "PNG":
        return {"compress_level": 6, "optimize": True}
    if fmt == "WEBP":
        return {"quality": quality, "method": 6}
    return {}


def process_image(filepath: Path, output_dir: Path, params: dict) -> dict:
    """处理单张图片，返回结果字典。"""
    try:
        with Image.open(filepath) as img:
            orig_w, orig_h = img.size
            orig_size = filepath.stat().st_size

            if params["operation"] == "resize":
                img = do_resize(img, params)
            elif params["operation"] == "crop":
                img = do_crop(img, params)
            elif params["operation"] == "rotate":
                img = do_rotate(img, params)
            elif params["operation"] == "watermark":
                img = do_watermark(img, params)

            result_w, result_h = img.size
            output_path = output_dir / filepath.name

            target_fmt = params.get("convert_format")
            if target_fmt:
                output_path = output_path.with_suffix(f".{target_fmt}")
                if target_fmt.upper() in ("JPEG", "JPG") and img.mode in ("RGBA", "LA", "P"):
                    bg = Image.new("RGB", img.size, (255, 255, 255))
                    if img.mode == "P":
                        img = img.convert("RGBA")
                    bg.paste(img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None)
                    img = bg

            save_kwargs = get_save_params(output_path.suffix, params.get("quality", 85))
            img.save(output_path, **save_kwargs)

            result_size = output_path.stat().st_size
            return {
                "filename": filepath.name,
                "ok": True,
                "orig_dims": f"{orig_w}x{orig_h}",
                "result_dims": f"{result_w}x{result_h}",
                "orig_kb": orig_size / 1024,
                "result_kb": result_size / 1024,
            }
    except Exception as e:
        return {"filename": filepath.name, "ok": False, "error": str(e)}


def do_resize(img, params):
    w, h = params["size"]
    if params.get("keep_aspect", True):
        ratio = img.width / img.height
        target_ratio = w / h
        if ratio > target_ratio:
            h = int(w / ratio)
        else:
            w = int(h * ratio)
    resampler = getattr(Resampling, params.get("filter", "LANCZOS"), Resampling.LANCZOS)
    result = img.resize((w, h), resampler)
    if img.mode in ("RGBA", "LA"):
        result = result.convert(img.mode)
    return result


def do_crop(img, params):
    cw, ch = params["size"]
    gravity = params.get("gravity", "center")
    if gravity == "center":
        left = (img.width - cw) // 2
        top = (img.height - ch) // 2
    elif gravity == "top_left":
        left, top = 0, 0
    elif gravity == "top_right":
        left, top = img.width - cw, 0
    elif gravity == "bottom_left":
        left, top = 0, img.height - ch
    elif gravity == "bottom_right":
        left, top = img.width - cw, img.height - ch
    else:
        left, top = (img.width - cw) // 2, (img.height - ch) // 2
    return img.crop((left, top, left + cw, top + ch))


def do_rotate(img, params):
    expand = params.get("expand", True)
    if params.get("auto_orient"):
        exif = img.getexif()
        orientation = exif.get(0x0112, 1)
        orientation_map = {
            3: 180, 6: 270, 8: 90,
        }
        angle = orientation_map.get(orientation, 0)
    else:
        angle = params.get("angle", 0)
    return img.rotate(angle, expand=expand)


def do_watermark(img, params):
    from PIL import ImageDraw, ImageFont

    result = img.copy().convert("RGBA")
    overlay = Image.new("RGBA", result.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    text = params.get("text", "")
    position = params.get("position", "bottom_right")
    opacity = int(255 * params.get("opacity", 0.5))
    font_size = params.get("font_size", 24)
    font = _load_font(font_size)

    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    margin = 10

    positions = {
        "top_left": (margin, margin),
        "top_right": (img.width - tw - margin, margin),
        "bottom_left": (margin, img.height - th - margin),
        "bottom_right": (img.width - tw - margin, img.height - th - margin),
        "center": ((img.width - tw) // 2, (img.height - th) // 2),
    }
    px, py = positions.get(position, positions["bottom_right"])
    draw.text((px, py), text, font=font, fill=(255, 255, 255, opacity))

    composited = Image.alpha_composite(result, overlay)
    if img.mode not in ("RGBA", "LA", "PA", "P"):
        composited = composited.convert("RGB")
    return composited


def _load_font(size):
    from PIL import ImageFont
    if os.name == "nt":
        for fp in ["C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/simsun.ttc", "C:/Windows/Fonts/arial.ttf"]:
            if os.path.isfile(fp):
                return ImageFont.truetype(fp, size)
    else:
        for fp in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
            if os.path.isfile(fp):
                return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


# ── Rich CLI 交互层 ────────────────────────────────────────────

if _HAS_RICH:
    console = Console()

    def print_banner():
        if _HAS_PYFIGLET:
            title = pyfiglet.figlet_format("ImgForge", font="larry3d")
        else:
            title = "  ImgForge\n"

        for line in title.rstrip("\n").split("\n"):
            console.print(line, style="bold bright_cyan")

    def print_section(text):
        console.print(f"\n[bold yellow]▸[/] {text}")

    def info(text):
        console.print(f"  [dim]ℹ[/] {text}")

    def success(text):
        console.print(f"  [green]✓[/] {text}")

    def warn(text):
        console.print(f"  [yellow]⚠[/] {text}")

    def error(text):
        console.print(f"  [red]✗[/] {text}")

    def ask_path(prompt_text):
        console.print(f"\n[bold yellow]▸[/] {prompt_text}")
        while True:
            p = Prompt.ask("  📂 路径").strip().strip('"\'')
            p = os.path.normpath(p)
            if os.path.isdir(p):
                return p
            warn(f"目录不存在: {p}")
            if not Confirm.ask("  [bold]创建此目录？[/]", default=True):
                continue
            try:
                os.makedirs(p, exist_ok=True)
                success(f"已创建: {p}")
                return p
            except Exception as e:
                error(f"创建失败: {e}")

    def ask_size():
        print_section("目标尺寸")
        while True:
            raw = Prompt.ask("  📏 格式: 宽 高", default="1920 1080")
            raw = raw.replace("×", " ").replace("x", " ").replace(",", " ")
            try:
                parts = [int(x) for x in raw.split() if x]
                if len(parts) == 2 and parts[0] > 0 and parts[1] > 0:
                    return tuple(parts)
            except ValueError:
                pass
            warn("格式错误，请输入两个正整数，如 1920 1080")

    def ask_quality():
        if not Confirm.ask("\n[bold yellow]▸[/] 自定义输出质量？", default=False):
            return 85
        while True:
            q = IntPrompt.ask("  🎚️  质量 (1-100)", default=85)
            if 1 <= q <= 100:
                return q
            warn("质量必须在 1-100 之间")

    def ask_operation():
        print_section("选择操作模式")

        table = Table(show_header=False, box=box.SIMPLE, padding=(0, 2))
        table.add_column(style="cyan")
        table.add_column(style="dim")
        table.add_row("1. 缩放 (resize)", "等比/强制缩放至目标尺寸")
        table.add_row("2. 裁剪 (crop)", "居中裁剪至目标尺寸")
        table.add_row("3. 旋转 (rotate)", "按角度旋转或 EXIF 自适应")
        table.add_row("4. 水印 (watermark)", "添加文字水印")
        table.add_row("5. 格式转换", "转换为指定图片格式")
        console.print(table)

        choice = Prompt.ask("  🔧 选择", choices=["1", "2", "3", "4", "5"], default="1")
        return {"1": "resize", "2": "crop", "3": "rotate", "4": "watermark", "5": "convert"}[choice]

    def ask_convert_format():
        print_section("目标格式")
        table = Table(show_header=False, box=box.SIMPLE, padding=(0, 2))
        table.add_column(style="cyan")
        table.add_column(style="dim")
        table.add_row("jpg", "JPEG 有损压缩（推荐照片）")
        table.add_row("png", "PNG 无损（保留透明）")
        table.add_row("webp", "WebP 兼顾体积与质量")
        table.add_row("bmp", "BMP 未压缩")
        console.print(table)
        return Prompt.ask("  🖼️  格式", choices=["jpg", "png", "webp", "bmp"], default="jpg")

    def show_progress(files, process_fn):
        results = []
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            task = progress.add_task("[cyan]处理中…", total=len(files))
            for fp in files:
                progress.update(task, description=f"[cyan]{fp.name}")
                results.append(process_fn(fp))
                progress.advance(task)
        return results

    def show_summary(results, elapsed):
        total = len(results)
        ok = sum(1 for r in results if r["ok"])
        fail = total - ok
        orig_total = sum(r.get("orig_kb", 0) for r in results if r["ok"])
        result_total = sum(r.get("result_kb", 0) for r in results if r["ok"])

        table = Table(title="处理结果", box=box.ROUNDED, header_style="bold cyan")
        table.add_column("文件名", style="cyan", no_wrap=True)
        table.add_column("状态", width=6)
        table.add_column("原始尺寸", justify="right")
        table.add_column("结果尺寸", justify="right")

        for r in results:
            status = "[green]✓" if r["ok"] else f"[red]✗ {r.get('error', '')}"
            table.add_row(
                r["filename"], status,
                r.get("orig_dims", "-"), r.get("result_dims", "-"),
            )

        console.print()
        console.print(table)

        summary = Table(box=box.SIMPLE, show_header=False, padding=(0, 2))
        summary.add_column(style="bold", justify="right")
        summary.add_column()
        summary.add_row("总文件数", str(total))
        summary.add_row("[green]成功[/]", str(ok))
        if fail:
            summary.add_row("[red]失败[/]", str(fail))
        if orig_total > 0:
            ratio = (1 - result_total / orig_total) * 100
            summary.add_row("压缩率", f"{ratio:+.1f}%")
        summary.add_row("耗时", f"{elapsed:.1f}s")
        console.print(summary)

else:
    # 无 rich 时的简易回退
    def print_banner():
        print("=" * 56)
        print("  ImgForge  |  一键批量 · 万图随行")
        print("=" * 56)

    def print_section(text):
        print(f"\n--- {text} ---")

    def info(text):
        print(f"  ℹ {text}")

    def success(text):
        print(f"  ✓ {text}")

    def warn(text):
        print(f"  ⚠ {text}")

    def error(text):
        print(f"  ✗ {text}")

    def ask_path(prompt_text):
        print(f"\n{prompt_text}")
        while True:
            p = input("  路径: ").strip().strip('"\'')
            p = os.path.normpath(p)
            if os.path.isdir(p):
                return p
            print(f"  ⚠ 目录不存在: {p}")
            c = input("  创建? [c]是/[r]重输: ").lower()
            if c == "c":
                os.makedirs(p, exist_ok=True)
                return p

    def ask_size():
        print_section("目标尺寸")
        while True:
            raw = input("  宽 高 (如 1920 1080): ").replace("×", " ").replace("x", " ").replace(",", " ")
            try:
                parts = [int(x) for x in raw.split() if x]
                if len(parts) == 2 and parts[0] > 0 and parts[1] > 0:
                    return tuple(parts)
            except ValueError:
                pass
            print("  ✗ 格式错误")

    def ask_quality():
        if input("  自定义质量? [y/N]: ").lower() != "y":
            return 85
        return int(input("  质量 (1-100): ") or "85")

    def ask_operation():
        print_section("操作模式")
        print("  1. 缩放  2. 裁剪  3. 旋转  4. 水印  5. 格式转换")
        c = input("  选择 [1]: ").strip() or "1"
        return {"1": "resize", "2": "crop", "3": "rotate", "4": "watermark", "5": "convert"}.get(c, "resize")

    def ask_convert_format():
        return input("  目标格式 [jpg]: ").strip().lower() or "jpg"

    def show_progress(files, process_fn):
        results = []
        for i, fp in enumerate(files, 1):
            print(f"\r  [{i}/{len(files)}] {fp.name}…", end="", flush=True)
            results.append(process_fn(fp))
        print()
        return results

    def show_summary(results, elapsed):
        ok = sum(1 for r in results if r["ok"])
        print(f"\n{'=' * 50}")
        print(f"  总: {len(results)} | 成功: {ok} | 失败: {len(results) - ok} | {elapsed:.1f}s")
        for r in results:
            s = "✓" if r["ok"] else f"✗ {r.get('error', '')}"
            print(f"  {r['filename']:30s} {s}")


# ── 主流程 ─────────────────────────────────────────────────────

def main():
    print_banner()

    op = ask_operation()
    input_dir = ask_path("输入目录 — 要处理的图片所在位置")
    output_dir = ask_path("输出目录 — 处理结果保存位置")

    params = {"operation": op, "quality": 85}

    if op == "resize":
        width, height = ask_size()
        params["size"] = (width, height)
        params["quality"] = ask_quality()
        if _HAS_RICH:
            keep = Confirm.ask("  [bold yellow]▸[/] 保持宽高比？", default=True)
        else:
            keep = input("  保持宽高比? [Y/n]: ").strip().lower() != "n"
        params["keep_aspect"] = keep

    elif op == "crop":
        width, height = ask_size()
        params["size"] = (width, height)
        params["quality"] = ask_quality()

    elif op == "rotate":
        if _HAS_RICH:
            auto = Confirm.ask("  [bold yellow]▸[/] 使用 EXIF 自动旋转？", default=False)
        else:
            auto = input("  EXIF 自动旋转? [y/N]: ").lower() == "y"
        if auto:
            params["auto_orient"] = True
        else:
            if _HAS_RICH:
                params["angle"] = float(Prompt.ask("  🔄 旋转角度（度）", default="90"))
            else:
                params["angle"] = float(input("  旋转角度 (度) [90]: ") or "90")
        params["quality"] = ask_quality()

    elif op == "watermark":
        if _HAS_RICH:
            text = Prompt.ask("  [bold yellow]▸[/] 水印文字")
        else:
            text = input("  水印文字: ").strip()
        params["text"] = text
        if _HAS_RICH:
            params["opacity"] = float(Prompt.ask("  透明度 (0.0-1.0)", default="0.5"))
            pos = Prompt.ask("  位置", choices=["top_left", "top_right", "bottom_left", "bottom_right", "center"], default="bottom_right")
        else:
            params["opacity"] = float(input("  透明度 [0.5]: ") or "0.5")
            pos = input("  位置 [bottom_right]: ").strip() or "bottom_right"
        params["position"] = pos
        if _HAS_RICH:
            params["font_size"] = IntPrompt.ask("  字号", default=24)
        else:
            params["font_size"] = int(input("  字号 [24]: ") or "24")
        params["quality"] = ask_quality()

    elif op == "convert":
        params["convert_format"] = ask_convert_format()
        params["quality"] = ask_quality()

    # 收集文件
    files = sorted(
        p for p in Path(input_dir).glob("*")
        if p.is_file() and p.suffix.lower() in SUPPORTED_SUFFIXES
    )

    if not files:
        error("未找到支持的图片文件！")
        info(f"支持的格式: {', '.join(SUPPORTED_SUFFIXES)}")
        return

    info(f"找到 {len(files)} 张图片")

    if _HAS_RICH:
        if not Confirm.ask("\n[bold yellow]▸[/] 开始处理？", default=True):
            console.print("[dim]已取消。[/]")
            return
    else:
        if input(f"\n  处理 {len(files)} 张图片? [Y/n]: ").lower() == "n":
            return

    output_dir = os.path.normpath(output_dir)
    os.makedirs(output_dir, exist_ok=True)

    # 执行批量处理
    def process_one(fp):
        return process_image(fp, Path(output_dir), params)

    t0 = time.perf_counter()
    results = show_progress(files, process_one)
    elapsed = time.perf_counter() - t0

    show_summary(results, elapsed)

    # 系统信息
    if _HAS_RICH:
        console.print(f"\n[dim]🖥️  Python {sys.version.split()[0]}  |  {os.name}  |  {output_dir}[/]")


if __name__ == "__main__":
    main()
