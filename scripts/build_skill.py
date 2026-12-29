"""Package just the WorkBuddy skill and optionally exercise it in a temporary directory."""

import argparse
import json
import subprocess
import sys
import tomllib
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/workbuddy/pic2sheet"
FILES = ("SKILL.md", "scripts/run.py", "assets/example.p2s.json", "LICENSE")


def verify(bundle: Path) -> None:
    from openpyxl import load_workbook
    from pic2sheet import Template
    from PIL import Image, ImageDraw, ImageFont

    with TemporaryDirectory(prefix="pic2sheet ") as base:
        tmp = Path(base)
        with ZipFile(bundle) as archive:
            if sorted(archive.namelist()) != sorted(f"pic2sheet/{name}" for name in FILES):
                raise ValueError("Unexpected skill files")
            for name in FILES:
                source = ROOT / name if name == "LICENSE" else SKILL / name
                if archive.read(f"pic2sheet/{name}") != source.read_bytes():
                    raise ValueError(f"Skill file mismatch: {name}")
            archive.extractall(tmp)
        skill = tmp / "pic2sheet"
        template = skill / "assets/example.p2s.json"
        Template.model_validate_json(template.read_bytes())
        images = tmp / "测试 图片"
        images.mkdir()
        img = Image.new("RGB", (720, 160), "white")
        ImageDraw.Draw(img).text(
            (60, 40), "SKU: 00123", font=ImageFont.load_default(size=64), fill="black"
        )
        img.save(images / "01.png")
        (images / "02.png").write_bytes(b"invalid")
        output = tmp / "检查.xlsx"
        command = [
            sys.executable,
            str(skill / "scripts/run.py"),
            "--cli",
            str(
                Path(sys.executable).with_name(
                    "pic2sheet.exe" if sys.platform == "win32" else "pic2sheet"
                )
            ),
            "--input",
            str(images),
            "--template",
            str(template),
            "--output",
            str(output),
        ]
        result = subprocess.run(command, cwd=tmp, stdout=subprocess.PIPE, check=True)
        stats = json.loads(result.stdout)
        book = load_workbook(output)
        rows = list(book["数据结果"].values)
        book.close()
        if len(rows) != 3 or rows[1][0] != "00123" or rows[2][-2] != "失败":
            raise ValueError(f"Unexpected rows: {rows}")
        if (stats["total"], stats["ok"], stats["review"], stats["failed"]) != (2, 1, 0, 1):
            raise ValueError(f"Unexpected CLI counts: {stats}")
        print("Verified extracted skill, local OCR, CLI counts and XLSX rows.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Test using installed local CLI")
    args = parser.parse_args()
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"][
        "version"
    ]
    bundle = ROOT / "dist" / f"pic2sheet-workbuddy-{version}.zip"
    bundle.parent.mkdir(exist_ok=True)
    with ZipFile(bundle, "w", compression=ZIP_DEFLATED) as archive:
        for name in FILES:
            archive.write(ROOT / name if name == "LICENSE" else SKILL / name, f"pic2sheet/{name}")
    print(bundle)
    if args.verify:
        verify(bundle)


if __name__ == "__main__":
    main()
