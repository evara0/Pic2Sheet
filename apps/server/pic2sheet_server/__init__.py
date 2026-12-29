"""A loopback-only, one-batch-at-a-time adapter. Never accept client paths."""

import sys
from io import BytesIO
from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryDirectory
from threading import BoundedSemaphore
from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from openpyxl import load_workbook
from pic2sheet import Template, run_batch
from pic2sheet.ocr import EXTENSIONS, MAX_BYTES
from pydantic import ValidationError

DIST = (
    (Path(sys._MEIPASS) / "web" / "dist")
    if getattr(sys, "frozen", False)
    else (Path(__file__).resolve().parents[2] / "web" / "dist")
)
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def create_app(port=8765):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    slot = BoundedSemaphore(1)
    host = f"127.0.0.1:{port}"

    @app.middleware("http")
    async def local_only(request: Request, call_next):
        headers = request.headers
        if headers.get("host") != host or headers.get("origin") not in (None, "http://" + host):
            return JSONResponse({"detail": "仅限本地工作台访问"}, 403)
        if request.method == "POST":
            size = headers.get("content-length", "")
            if not size.isdecimal() or int(size) > 202 * 1024 * 1024:
                return JSONResponse({"detail": "请分批上传，每批最多 200 MiB"}, 413)
        response = await call_next(request)
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/api/schema")
    def schema():
        return Template.model_json_schema()

    @app.post("/api/workbook")
    def workbook(file: Annotated[UploadFile, File()]):
        if (
            not (file.filename or "").lower().endswith(".xlsx")
            or (file.size or 0) > 4 * 1024 * 1024
        ):
            raise HTTPException(422, "请选择不超过 4 MiB 的 XLSX 文件")
        try:
            book = load_workbook(BytesIO(file.file.read()), read_only=True, data_only=True)
            try:
                sheet = book.worksheets[0]
                if (sheet.max_column or 0) > 131 or (sheet.max_row or 0) > 100001:
                    raise ValueError("工作表过大")
                rows = list(sheet.iter_rows(min_row=1, max_row=201, max_col=131, values_only=True))
                width = (
                    max((i + 1 for i, value in enumerate(rows[0]) if value is not None), default=0)
                    if rows
                    else 0
                )
                rows = [row[:width] for row in rows if any(value is not None for value in row)]
            finally:
                book.close()
        except Exception as exc:
            raise HTTPException(422, "无法读取 XLSX 工作簿") from exc
        return {
            "rows": [[str(value) if value is not None else "" for value in row] for row in rows]
        }

    @app.post("/api/run")
    def run(template: Annotated[str, Form()], files: Annotated[list[UploadFile], File()]):
        try:
            config = Template.model_validate_json(template)
        except ValidationError as e:
            raise HTTPException(422, e.errors()[0]["msg"]) from e
        if len(files) > 200 or sum(f.size or 0 for f in files) > 200 * 1024 * 1024:
            raise HTTPException(413, "每批最多 200 张、合计 200 MiB")
        if not slot.acquire(blocking=False):
            raise HTTPException(409, "已有任务正在执行")
        try:
            with TemporaryDirectory(prefix="p2s-") as directory:
                paths = []
                names = set()
                for index, f in enumerate(files):
                    name = f.filename or ""
                    if (
                        not name
                        or any(c in name for c in '/\\:*?"<>|')
                        or Path(name).suffix.lower() not in EXTENSIONS
                        or Path(name).is_reserved()
                        or name.casefold() in names
                    ):
                        raise HTTPException(422, "图片文件名无效、重复或格式不支持")
                    if (f.size or 0) > MAX_BYTES:
                        raise HTTPException(413, "单张图片不能超过 20 MiB")
                    names.add(name.casefold())
                    path = Path(directory) / str(index) / name
                    path.parent.mkdir()
                    with path.open("xb") as stream:
                        copyfileobj(f.file, stream)
                    paths.append(path)
                output = Path(directory) / "result.xlsx"
                stats = run_batch(paths, config, output)
                return Response(
                    output.read_bytes(),
                    media_type=XLSX,
                    headers={
                        "Content-Disposition": 'attachment; filename="result.xlsx"',
                        **{f"X-{k}": str(v) for k, v in stats.items()},
                    },
                )
        finally:
            slot.release()

    if DIST.is_dir():
        app.mount("/", StaticFiles(directory=DIST, html=True))
    return app
