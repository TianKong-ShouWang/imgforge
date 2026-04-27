SUPPORTED_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tiff", ".tif")

# Extensions to Pillow format mapping
EXTENSION_TO_FORMAT = {
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
    ".png": "PNG",
    ".bmp": "BMP",
    ".webp": "WEBP",
    ".tiff": "TIFF",
    ".tif": "TIFF",
}


def get_save_params(format_name: str, quality: int = 85) -> dict:
    """返回格式特定的保存参数。"""
    fmt = format_name.upper()
    if fmt in ("JPEG", "JPG"):
        return {"quality": quality, "optimize": True}
    if fmt == "PNG":
        return {"compress_level": 6, "optimize": True}
    if fmt == "WEBP":
        return {"quality": quality, "method": 6}
    if fmt == "BMP":
        return {}
    if fmt == "TIFF":
        return {"compression": "tiff_lzw"}
    return {}
