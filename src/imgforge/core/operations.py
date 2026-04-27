from __future__ import annotations

from PIL import Image
from PIL.Image import Resampling

from imgforge.core.types import (
    CompressParams,
    ConvertParams,
    CropParams,
    FilterMode,
    ProcessingResult,
    ResizeParams,
    RotateParams,
    WatermarkParams,
    Gravity,
)
from imgforge.core.formats import get_save_params

FILTER_MAP = {
    FilterMode.LANCZOS: Resampling.LANCZOS,
    FilterMode.BICUBIC: Resampling.BICUBIC,
    FilterMode.BILINEAR: Resampling.BILINEAR,
    FilterMode.NEAREST: Resampling.NEAREST,
    FilterMode.HAMMING: Resampling.HAMMING,
    FilterMode.BOX: Resampling.BOX,
}


def resize_image(img: Image.Image, params: ResizeParams) -> Image.Image:
    """纯函数：缩放图片，返回新 Image 对象。"""
    if params.scale is not None:
        w = int(img.width * params.scale)
        h = int(img.height * params.scale)
    else:
        w, h = params.width, params.height

    resample = FILTER_MAP.get(params.filter, Resampling.LANCZOS)

    if params.keep_aspect and params.scale is None:
        img_ratio = img.width / img.height
        target_ratio = w / h
        if img_ratio > target_ratio:
            h = int(w / img_ratio)
        else:
            w = int(h * img_ratio)

    resized = img.resize((w, h), resample)

    if img.mode in ("RGBA", "LA", "P"):
        resized = resized.convert(img.mode if img.mode != "P" else "RGBA")

    return resized


def crop_image(img: Image.Image, params: CropParams) -> Image.Image:
    """纯函数：裁剪图片。"""
    if params.width > 0 and params.height > 0:
        left, top = _gravity_offset(img.width, img.height, params.width, params.height, params.gravity)
        box = (left, top, left + params.width, top + params.height)
    else:
        box = (params.left, params.top, params.right, params.bottom)

    return img.crop(box)


def rotate_image(img: Image.Image, params: RotateParams) -> Image.Image:
    """纯函数：旋转图片。"""
    if params.auto_orient:
        from PIL.Image import Transpose
        return _auto_orient(img)
    return img.rotate(params.angle, expand=params.expand)


def apply_watermark(img: Image.Image, params: WatermarkParams) -> Image.Image:
    """纯函数：添加水印。"""
    from PIL import ImageDraw, ImageFont

    result = img.copy().convert("RGBA")
    overlay = Image.new("RGBA", result.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    if params.image_path:
        wm = Image.open(params.image_path).convert("RGBA")
        px, py = _gravity_position(img.width, img.height, wm.width, wm.height, params.position)
        alpha = wm.getchannel("A").point(lambda x: int(x * params.opacity))
        wm.putalpha(alpha)
        overlay.paste(wm, (px, py), wm)
    elif params.text:
        font = _load_font(params.font_size)
        bbox = draw.textbbox((0, 0), params.text, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        px, py = _gravity_position(img.width, img.height, tw, th, params.position)
        alpha = int(255 * params.opacity)
        draw.text((px, py), params.text, font=font, fill=(255, 255, 255, alpha))

    composited = Image.alpha_composite(result, overlay)
    # JPEG 等不支持透明通道的格式，回落为 RGB
    if img.mode not in ("RGBA", "LA", "PA", "P"):
        composited = composited.convert("RGB")
    return composited


def convert_format(img: Image.Image, params: ConvertParams) -> Image.Image:
    """纯函数：格式转换准备（实际转换在保存时完成）。"""
    fmt = params.format.upper()
    if fmt in ("JPEG", "JPG") and img.mode in ("RGBA", "LA", "P"):
        background = Image.new("RGB", img.size, (255, 255, 255))
        if img.mode == "P":
            img = img.convert("RGBA")
        background.paste(img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None)
        return background
    return img.copy()


def compress_image(img: Image.Image, params: CompressParams) -> Image.Image:
    """纯函数：压缩准备 — 去除元数据等。"""
    if params.strip_metadata:
        data = list(img.getdata())
        result = Image.new(img.mode, img.size)
        result.putdata(data)
        return result
    return img.copy()


def _gravity_offset(iw: int, ih: int, cw: int, ch: int, gravity: Gravity) -> tuple[int, int]:
    """计算裁剪时的左上角偏移。"""
    match gravity:
        case Gravity.TOP_LEFT:
            return 0, 0
        case Gravity.TOP_RIGHT:
            return iw - cw, 0
        case Gravity.BOTTOM_LEFT:
            return 0, ih - ch
        case Gravity.BOTTOM_RIGHT:
            return iw - cw, ih - ch
        case Gravity.CENTER:
            return (iw - cw) // 2, (ih - ch) // 2


def _gravity_position(cw: int, ch: int, ew: int, eh: int, gravity: Gravity) -> tuple[int, int]:
    """计算元素放置位置。"""
    match gravity:
        case Gravity.TOP_LEFT:
            return 10, 10
        case Gravity.TOP_RIGHT:
            return cw - ew - 10, 10
        case Gravity.BOTTOM_LEFT:
            return 10, ch - eh - 10
        case Gravity.BOTTOM_RIGHT:
            return cw - ew - 10, ch - eh - 10
        case Gravity.CENTER:
            return (cw - ew) // 2, (ch - eh) // 2


def _load_font(size: int):
    """加载字体，优先系统字体。"""
    from PIL import ImageFont
    import os

    if os.name == "nt":
        font_paths = [
            "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/simsun.ttc",
            "C:/Windows/Fonts/arial.ttf",
        ]
    else:
        font_paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/TTF/DejaVuSans.ttf",
        ]
    for fp in font_paths:
        if os.path.isfile(fp):
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def _auto_orient(img: Image.Image) -> Image.Image:
    """根据 EXIF 方向信息自动旋转。"""
    from PIL.Image import Transpose

    exif = img.getexif()
    orientation = exif.get(0x0112, 1)

    orientation_map = {
        2: (Transpose.FLIP_LEFT_RIGHT,),
        3: (Transpose.ROTATE_180,),
        4: (Transpose.FLIP_TOP_BOTTOM,),
        5: (Transpose.TRANSPOSE,),
        6: (Transpose.ROTATE_270,),
        7: (Transpose.TRANSVERSE,),
        8: (Transpose.ROTATE_90,),
    }

    if orientation in orientation_map:
        for method in orientation_map[orientation]:
            img = img.transpose(method)
    return img
