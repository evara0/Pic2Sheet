"""Generate synthetic local fixtures with a Chinese TrueType font."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def generate(directory: Path, font: str):
    directory.mkdir(parents=True, exist_ok=False)
    face = ImageFont.truetype(font, 52)
    for name, line in [("01.png", "编号：00123"), ("02.png", "名称：水杯")]:
        image = Image.new("RGB", (760, 200), "white")
        ImageDraw.Draw(image).text((50, 48), line, fill="black", font=face)
        image.save(directory / name)
    (directory / "03.jpg").write_bytes(b"broken")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--font", default="msyh.ttc")
    args = parser.parse_args()
    generate(args.directory, args.font)
