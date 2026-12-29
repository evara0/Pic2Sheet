"""Check table column positions using mock results in a real Edge browser."""

import json
import threading
import time
from pathlib import Path

import uvicorn
from pic2sheet_server import create_app
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def check():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1360, "height": 850})
        page.route("**/api/run", lambda route: route.fulfill(status=200, body="mock"))
        page.route(
            "**/api/workbook",
            lambda route: route.fulfill(
                status=200,
                content_type="application/json",
                body=json.dumps(
                    {
                        "rows": [
                            [
                                "型号",
                                "公司",
                                "出厂编号",
                                "执行标准",
                                "生产日期",
                                "来源图片",
                                "状态",
                                "原因",
                            ],
                            [
                                "Demo-A",
                                "",
                                "00123",
                                "",
                                "2026-10",
                                "合成标签_123456789012345_1_456.jpg",
                                "正常",
                                "",
                            ],
                            [
                                "另一个型号",
                                "某公司",
                                "00124",
                                "",
                                "2026-11",
                                "another-long-file-name-123456789.jpg",
                                "待复核",
                                "缺少信息",
                            ],
                        ]
                    }
                ),
            ),
        )
        page.goto("http://127.0.0.1:18766")
        template = {
            "schema_version": "1.0",
            "name": "对齐测试",
            "row_mode": "one_image_one_row",
            "fields": [
                {
                    "id": f"field_{i}",
                    "name": name,
                    "type": "text",
                    "source": "ocr",
                    "required": False,
                    "extract": {"method": "anchor", "direction": "right", "keywords": [name]},
                }
                for i, name in enumerate(["型号", "公司", "出厂编号", "执行标准", "生产日期"])
            ],
        }
        page.locator('input[accept=".json,.xlsx"]').set_input_files(
            {
                "name": "template.json",
                "mimeType": "application/json",
                "buffer": json.dumps(template, ensure_ascii=False).encode(),
            }
        )
        page.wait_for_function("document.querySelector('input[maxlength]')?.value === '对齐测试'")
        page.locator("input[multiple]").set_input_files(
            {"name": "test.png", "mimeType": "image/png", "buffer": b"test"}
        )
        page.get_by_text("开始识别").click()
        page.locator(".preview-table tbody tr").first.wait_for()
        for width in (800, 1360, 1920):
            page.set_viewport_size({"width": width, "height": 850})
            container = page.locator(".preview-container")
            for scroll in (0, 5000):
                container.evaluate("(element, x) => element.scrollLeft = x", scroll)
                headers = page.locator(".preview-table th")
                rows = page.locator(".preview-table tbody tr")
                for i in range(headers.count()):
                    head = headers.nth(i).bounding_box()
                    for row in rows.all():
                        cell = row.locator("td").nth(i).bounding_box()
                        assert abs(head["x"] - cell["x"]) < 0.5
                        assert abs(head["width"] - cell["width"]) < 0.5
        page.set_viewport_size({"width": 1360, "height": 850})
        page.locator(".preview-container").evaluate("element => element.scrollLeft = 0")
        page.screenshot(path=str(ROOT / ".local/preview-alignment.png"), full_page=True)
        browser.close()
    print("Preview alignment passed at three widths and both scroll positions")


if __name__ == "__main__":
    server = uvicorn.Server(
        uvicorn.Config(create_app(18766), host="127.0.0.1", port=18766, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        for _ in range(100):
            if server.started:
                break
            time.sleep(0.05)
        if not server.started:
            raise RuntimeError("本机端口 18766 不可用")
        check()
    finally:
        server.should_exit = True
        thread.join(5)
