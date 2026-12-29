"""Run after building apps/web. Requires Windows, Edge and Playwright."""

import subprocess
import sys
import threading
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import uvicorn
from openpyxl import load_workbook
from pic2sheet_server import create_app
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/workbuddy/pic2sheet"


def data(path):
    wb = load_workbook(path)
    try:
        return [[(c.value, c.data_type) for c in row] for row in wb.active]
    finally:
        wb.close()


def check(tmp):
    images = tmp / "images"
    subprocess.run([sys.executable, ROOT / "scripts/make_demo.py", images], check=True)
    template = tmp / "edited.json"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1360, "height": 850})
        page.goto("http://127.0.0.1:18765")
        page.locator('input[accept=".json,.xlsx"]').set_input_files(
            SKILL / "assets/example.p2s.json"
        )
        page.wait_for_function("""document.querySelector('input[maxlength]')?.value==='标签编号'""")
        page.get_by_label("列名 1").fill("货号")
        with page.expect_download() as download:
            page.get_by_text("导出模板").click()
        download.value.save_as(template)
        page.locator("input[multiple]").set_input_files(list(images.iterdir()))
        page.get_by_text("开始识别").click()
        with page.expect_download() as download:
            page.get_by_text("下载 Excel").click()
        download.value.save_as(tmp / "browser.xlsx")
        page.screenshot(path=str(ROOT / ".local/desktop.png"), full_page=True)
        page.reload()
        demo = ROOT / "examples/products"
        page.locator('input[accept=".json,.xlsx"]').set_input_files(demo / "template.p2s.json")
        page.wait_for_function("""document.querySelector('input[maxlength]')?.value==='商品清单'""")
        page.locator("input[multiple]").set_input_files(sorted(demo.glob("*.png")))
        page.get_by_text("开始识别").click()
        page.locator(".preview-table tbody tr").nth(2).wait_for()
        assert page.locator(".preview-table tbody td").all_text_contents() == [
            "00123",
            "保温水杯",
            "01.png",
            "正常",
            "—",
            "00124",
            "双肩背包",
            "02.png",
            "正常",
            "—",
            "—",
            "折叠雨伞",
            "03.png",
            "待复核",
            "缺少货号",
        ]
        page.screenshot(path=str(ROOT / ".local/workbench.png"), full_page=True)
        with page.expect_download() as download:
            page.get_by_text("下载 Excel").click()
        download.value.save_as(tmp / "products.xlsx")
        assert data(tmp / "products.xlsx")[1][0] == ("00123", "s")
        browser.close()

    subprocess.run(
        [
            sys.executable,
            SKILL / "scripts/run.py",
            "--cli",
            Path(sys.executable).with_name("pic2sheet.exe"),
            "--input",
            images,
            "--template",
            template,
            "--output",
            tmp / "skill.xlsx",
        ],
        check=True,
    )
    rows = data(tmp / "browser.xlsx")
    assert rows == data(tmp / "skill.xlsx")
    assert rows[0][0][0] == "货号" and rows[1][0] == ("00123", "s")
    assert [r[-2][0] for r in rows[1:]] == ["正常", "待复核", "失败"]
    print("Edge -> Skill roundtrip OK")


if __name__ == "__main__":
    server = uvicorn.Server(
        uvicorn.Config(create_app(18765), host="127.0.0.1", port=18765, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        for _ in range(100):
            if server.started:
                break
            time.sleep(0.05)
        if not server.started:
            raise RuntimeError("工作台未能启动，请检查本机端口 18765")
        with TemporaryDirectory() as directory:
            check(Path(directory))
    finally:
        server.should_exit = True
        thread.join(5)
