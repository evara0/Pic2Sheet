"""Shared entry point for the CLI and the local HTTP service."""

from collections.abc import Callable, Iterable
from pathlib import Path
from shutil import copyfileobj
from tempfile import SpooledTemporaryFile

from openpyxl import Workbook
from openpyxl.cell import WriteOnlyCell
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE

from .ocr import Block, extract, recognize
from .template import META, Template


def _row(image, template, reader):
    fields = template.fields
    row = [image.name if f.source == "filename" else "" for f in fields]
    issues = []
    try:
        blocks = reader(image)
    except Exception as exc:  # noqa: BLE001 - isolate image decoder and inference failures
        return row + [image.name, "失败", f"图片读取或识别失败 ({type(exc).__name__})"], "failed"
    for i, field in enumerate(fields):
        if field.extract:
            row[i], conflict = extract(blocks, field.extract.keywords)
            if conflict:
                issues.append(f"{field.name}有多个候选值")
            elif not row[i] and field.required:
                issues.append(f"缺少{field.name}")
    return row + [
        image.name,
        "待复核" if issues else "正常",
        "；".join(issues),
    ], "review" if issues else "ok"


def _cell(sheet, value):
    cell = WriteOnlyCell(sheet, value=ILLEGAL_CHARACTERS_RE.sub("", value))
    cell.data_type = "s"
    return cell


def run_batch(
    images: Iterable[Path],
    template: Template,
    output: Path,
    *,
    reader: Callable[[Path], list[Block]] | None = None,
):
    paths = sorted(images, key=lambda p: (p.name.casefold(), p.name))
    if not paths:
        raise ValueError("没有可处理的图片")
    if output.suffix.lower() != ".xlsx":
        raise ValueError("输出文件应为 .xlsx")
    if output.exists():
        raise FileExistsError(f"文件已存在 {output}")
    counts = {"total": len(paths), "ok": 0, "review": 0, "failed": 0}
    book = Workbook(write_only=True)
    sheet = book.create_sheet("数据结果")
    sheet.freeze_panes = "A2"
    headers = [f.name for f in template.fields] + list(META)
    sheet.append([_cell(sheet, c) for c in headers])
    for path in paths:
        row, status = _row(path, template, reader or recognize)
        counts[status] += 1
        sheet.append([_cell(sheet, c) for c in row])
    with SpooledTemporaryFile(max_size=8 * 1024 * 1024) as tmp:
        book.save(tmp)
        tmp.seek(0)
        with output.open("xb") as dest:
            copyfileobj(tmp, dest)
    return counts
