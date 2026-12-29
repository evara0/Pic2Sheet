"""Check RapidOCR artifacts in the locked environment or a PyInstaller bundle."""

import hashlib
import sys
from pathlib import Path

MODELS = {
    "PP-OCRv6_det_small.onnx": "090f04abcd9d9a7498bc4ebf677e4cb9bdce1fe4197ddb7e529f1ef44e1ff94f",
    "PP-OCRv6_rec_small.onnx": "6f327246b50388f3c176ae304bd95767ea6dc0c9ae92153ef8cbe210b3c14884",
    "ch_ppocr_mobile_v2.0_cls_mobile.onnx": "e47acedf663230f8863ff1ab0e64dd2d82b838fceb5957146dab185a89d6215c",
}


def check(root):
    folder = root / "rapidocr/models"
    licenses = root / "rapidocr-3.10.1.dist-info/licenses"
    attribution = (licenses / "MODEL_LICENSES.md").read_text("utf8")
    if "Apache License" not in (licenses / "LICENSE").read_text("utf8"):
        raise ValueError("Missing RapidOCR license")
    if {p.name for p in folder.glob("*.onnx")} != MODELS.keys():
        raise ValueError("Unexpected RapidOCR models")
    for name, expected in MODELS.items():
        if (
            hashlib.sha256((folder / name).read_bytes()).hexdigest() != expected
            or expected not in attribution
        ):
            raise ValueError(f"Model or notice mismatch: {name}")
    print(f"Verified {len(MODELS)} RapidOCR models and attribution")


if __name__ == "__main__":
    import sysconfig

    check(Path(sys.argv[1] if len(sys.argv) > 1 else sysconfig.get_path("purelib")))
