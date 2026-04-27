import logging
import sys

try:
    from rich.logging import RichHandler

    _has_rich = True
except ImportError:
    _has_rich = False


def setup_logging(verbose: bool = False, quiet: bool = False, log_file: str = "") -> None:
    """配置日志系统。"""
    if quiet:
        level = logging.WARNING
    elif verbose:
        level = logging.DEBUG
    else:
        level = logging.INFO

    root = logging.getLogger("imgforge")
    root.setLevel(level)

    if root.handlers:
        return

    if _has_rich:
        handler: logging.Handler = RichHandler(
            rich_tracebacks=True,
            show_time=False,
            show_path=False,
        )
    else:
        handler = logging.StreamHandler(sys.stderr)
        fmt = logging.Formatter("%(levelname)-7s %(message)s")
        handler.setFormatter(fmt)

    root.addHandler(handler)

    if log_file:
        fh = logging.FileHandler(log_file, encoding="utf-8")
        fh.setLevel(logging.DEBUG)
        fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)-7s %(name)s %(message)s"))
        root.addHandler(fh)
