from dataclasses import dataclass
from functools import cache
from pathlib import Path
from threading import Lock

from PIL import Image, ImageOps

EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tif", ".tiff"}
MAX_BYTES = 20 * 1024 * 1024
_lock = Lock()


@dataclass(frozen=True)
class Block:
    text: str
    left: float
    top: float
    right: float
    bottom: float
    confidence: float | None = None


@cache
def engine():
    from rapidocr import RapidOCR

    return RapidOCR(
        params={"Global.log_level": "error", "EngineConfig.onnxruntime.intra_op_num_threads": 4}
    )


def recognize(path: Path) -> list[Block]:
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("图片超过 20 MiB")
    with Image.open(path) as source:
        if source.width * source.height > 25_000_000:
            raise ValueError("图片超过 2500 万像素")
        im = ImageOps.exif_transpose(source).convert("RGB")
    with _lock:
        result = engine()(im)
    blocks = []
    if result.txts:
        for txt, box, score in zip(result.txts, result.boxes, result.scores, strict=True):
            xs, ys = zip(*box)
            blocks.append(Block(txt.strip(), min(xs), min(ys), max(xs), max(ys), float(score)))
    return blocks


def extract(blocks: list[Block], keywords: list[str]) -> tuple[str, bool]:
    """Only match label prefixes. Never choose between conflicting labels."""
    values = set()
    for label in blocks:
        for key in sorted(keywords, key=len, reverse=True):
            if not label.text.casefold().startswith(key.casefold()):
                continue
            rest = label.text[len(key) :]
            if rest and key.isascii() and rest[0].isascii() and rest[0].isalpha():
                continue
            value = rest.lstrip(" :：\t")
            if value:
                values.add(value)
            else:
                candidates = [
                    b
                    for b in blocks
                    if b.left >= label.right - 0.2 * (label.bottom - label.top)
                    and b.left > label.left
                    and b.text.strip(" :：")
                    and min(b.bottom, label.bottom) - max(b.top, label.top)
                    >= 0.5 * min(b.bottom - b.top, label.bottom - label.top)
                ]
                if candidates:
                    nearest = min(b.left for b in candidates)
                    values.update(b.text.lstrip(" :：") for b in candidates if b.left == nearest)
            break
    if len(values) == 1:
        return values.pop(), False
    return "", bool(values)
