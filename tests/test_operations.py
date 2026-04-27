from PIL import Image

from imgforge.core.operations import resize_image, crop_image, rotate_image
from imgforge.core.types import ResizeParams, CropParams, RotateParams, FilterMode, Gravity


def test_resize_keep_aspect():
    img = Image.new("RGB", (800, 400), color="red")
    params = ResizeParams(width=400, height=400, keep_aspect=True)
    result = resize_image(img, params)
    # 比例 2:1，所以宽度限制：400x200
    assert result.size == (400, 200)


def test_resize_no_keep_aspect():
    img = Image.new("RGB", (800, 400), color="red")
    params = ResizeParams(width=200, height=200, keep_aspect=False)
    result = resize_image(img, params)
    assert result.size == (200, 200)


def test_resize_scale():
    img = Image.new("RGB", (800, 600), color="red")
    params = ResizeParams(scale=0.5)
    result = resize_image(img, params)
    assert result.size == (400, 300)


def test_resize_rgba_preserved():
    img = Image.new("RGBA", (200, 200), color=(255, 0, 0, 128))
    params = ResizeParams(width=100, height=100, keep_aspect=False)
    result = resize_image(img, params)
    assert result.mode == "RGBA"
    assert result.size == (100, 100)


def test_crop_center():
    img = Image.new("RGB", (400, 400), color="blue")
    params = CropParams(width=200, height=200, gravity=Gravity.CENTER)
    result = crop_image(img, params)
    assert result.size == (200, 200)


def test_crop_absolute():
    img = Image.new("RGB", (400, 400), color="blue")
    params = CropParams(left=50, top=50, right=250, bottom=250)
    result = crop_image(img, params)
    assert result.size == (200, 200)


def test_rotate():
    img = Image.new("RGB", (200, 100), color="green")
    params = RotateParams(angle=90, expand=True)
    result = rotate_image(img, params)
    assert result.size == (100, 200)
