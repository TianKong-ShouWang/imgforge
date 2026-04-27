from __future__ import annotations

from imgforge.core.types import ProcessingResult


def print_summary(results: list[ProcessingResult], elapsed: float = 0.0) -> None:
    """打印处理摘要。"""
    total = len(results)
    succeeded = sum(1 for r in results if r.success)
    failed = total - succeeded

    try:
        from rich.console import Console
        from rich.table import Table

        console = Console()
        table = Table(title="处理结果")
        table.add_column("文件名", style="cyan", no_wrap=True)
        table.add_column("状态", style="")
        table.add_column("原始尺寸", style="dim")
        table.add_column("结果尺寸", style="dim")

        for r in results:
            status = "[green]OK" if r.success else f"[red]FAIL — {r.error}"
            table.add_row(r.filename, status, r.original_size, r.result_size)

        console.print(table)
    except ImportError:
        for r in results:
            status = "OK" if r.success else f"FAIL — {r.error}"
            print(f"  {r.filename:40s} {status:10s} {r.original_size:12s} → {r.result_size}")

    print(f"\n{'='*50}")
    print(f"  总计: {total}  |  成功: {succeeded}  |  失败: {failed}")
    if elapsed:
        print(f"  耗时: {elapsed:.1f}s")
    print(f"{'='*50}")
