import json
import subprocess
import sys
from io import BytesIO
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from openpyxl import load_workbook
from pic2sheet import Template, run_batch
from pic2sheet.ocr import Block, extract
from pic2sheet_server import create_app

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "templates/equipment/serial.p2s.json"
CONFIG = SAMPLE.read_text("utf8")
BASE = "http://127.0.0.1:8765"


def test_schema():
    assert (
        json.loads((ROOT / "packages/contracts/template.schema.json").read_text("utf8"))
        == Template.model_json_schema()
    )
    for sample in ROOT.glob("skills/**/example.p2s.json"):
        Template.model_validate_json(sample.read_bytes())


def test_extract():
    row = [
        Block("编号", 0, 0, 20, 10),
        Block("03", 45, 0, 50, 10),
        Block("01", 21, 2, 33, 12),
        Block("02", 21, 14, 33, 24),
    ]
    assert extract(row, ["编号"]) == ("01", False)
    assert extract([*row, Block("编号：04", 0, 20, 50, 30)], ["编号"]) == ("", True)
    assert extract([Block("SNOW", 0, 20, 50, 30)], ["SN"]) == ("", False)


def test_text_safe(tmp_path):
    output = tmp_path / "text.xlsx"

    def mock(_):
        return [Block("编号：=1+1", 0, 0, 10, 10)]

    run_batch([Path("=2.jpg")], Template.model_validate_json(CONFIG), output, reader=mock)
    wb = load_workbook(output)
    assert [(c.value, c.data_type) for c in wb.active[2][:2]] == [("=1+1", "s"), ("=2.jpg", "s")]
    wb.close()
    with pytest.raises(FileExistsError):
        run_batch([Path("any")], Template.model_validate_json(CONFIG), output, reader=mock)


def test_reject():
    with TestClient(create_app(), base_url=BASE) as client:
        assert client.get("/api/schema").status_code == 200
        for bad in [
            CONFIG.replace("1.0", "4.0"),
            CONFIG.replace("文件名", "编号"),
            CONFIG.replace("文件名", "状态"),
        ]:
            assert (
                client.post(
                    "/api/run", data={"template": bad}, files={"files": ("a.png", b"")}
                ).status_code
                == 422
            )
        for name in ["../escape.jpg", "file.pdf"]:
            assert (
                client.post(
                    "/api/run", data={"template": CONFIG}, files={"files": (name, b"")}
                ).status_code
                == 422
            )
        assert client.post("/api/run", headers={"origin": "https://example.com"}).status_code == 403


def test_workbook_import_and_preview():
    from openpyxl import Workbook

    book = Workbook(write_only=True)
    sheet = book.create_sheet()
    sheet.append(["编号", "名称"])
    sheet.append(["00123", "水杯"])
    data = BytesIO()
    book.save(data)
    with TestClient(create_app(), base_url=BASE) as client:
        response = client.post("/api/workbook", files={"file": ("test.xlsx", data.getvalue())})
        assert response.status_code == 200
        assert response.json()["rows"] == [["编号", "名称"], ["00123", "水杯"]]
        assert client.post("/api/workbook", files={"file": ("bad.xlsx", b"bad")}).status_code == 422


def rows(source):
    book = load_workbook(source)
    data = [[(c.value, c.data_type) for c in r] for r in book["数据结果"]]
    book.close()
    return data


@pytest.mark.skipif(sys.platform != "win32", reason="Windows CLI")
def test_real_skill_and_http(tmp_path):
    folder = tmp_path / "合成 标签"
    folder.mkdir()
    demo = ROOT / "examples/products"
    (folder / "01.png").write_bytes((demo / "01.png").read_bytes())
    (folder / "02.png").write_bytes((demo / "03.png").read_bytes())
    (folder / "03.jpg").write_bytes(b"broken")
    output = tmp_path / "结果.xlsx"
    command = [
        sys.executable,
        ROOT / "skills/workbuddy/pic2sheet/scripts/run.py",
        "--cli",
        Path(sys.executable).with_name("pic2sheet.exe"),
        "--input",
        folder,
        "--template",
        SAMPLE,
        "--output",
        output,
    ]
    stats = json.loads(subprocess.check_output(command))
    assert [stats[k] for k in ("total", "ok", "review", "failed")] == [3, 1, 1, 1]
    with TestClient(create_app(), base_url=BASE) as client:
        files = [
            ("files", (p.name, p.read_bytes())) for p in sorted(folder.iterdir(), reverse=True)
        ]
        response = client.post("/api/run", data={"template": CONFIG}, files=files)
        assert response.status_code == 200
        for key in ("total", "ok", "review", "failed"):
            assert int(response.headers["X-" + key]) == stats[key]
    result = rows(output)
    assert result == rows(BytesIO(response.content))
    assert result[1][0] == ("00123", "s")
    assert [row[-2][0] for row in result[1:]] == ["正常", "待复核", "失败"]
    assert subprocess.run(command, capture_output=True, check=False).returncode != 0
    assert rows(output) == result
