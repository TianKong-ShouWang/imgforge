"""所有内置默认值，单一真实来源。"""

import os

DEFAULT_QUALITY = 85
DEFAULT_FILTER = "LANCZOS"
DEFAULT_MAX_WORKERS = min(os.cpu_count() or 4, 8)
DEFAULT_FORMAT = "jpg"

SUPPORTED_FORMATS = ["jpg", "jpeg", "png", "bmp", "webp", "tiff"]
