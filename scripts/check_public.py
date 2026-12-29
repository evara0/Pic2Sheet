"""Review Git candidates and optionally export an unversioned source snapshot."""

import argparse
import hashlib
import posixpath
import re
import subprocess
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "scripts/public-files.txt"
PRIVATE = re.compile(
    r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----|(?:gh[pousr]_|github_pat_)[\w]{24,}"
    r"|AKIA[A-Z0-9]{16}|sk-[\w-]{24,}|https?://[^/\s]+:[^/\s]+@"
    r"|[A-Z]:[\\/]+Users[\\/]+[^\\/\s]+|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}"
    r"|(?:password|secret|api[_-]?key|access[_-]?token)\s*[:=]\s*['\"][^'\"]{8,}",
    re.IGNORECASE,
)
LINK = re.compile(r"!?\[[^\]\n]*\]\(([^)\s]+)\)")
BINARY = {".png", ".ico"}


def candidates():
    raw = subprocess.check_output(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=ROOT)
    paths = set(raw.decode().split("\0")) - {""}
    approved = set((ROOT / MANIFEST).read_text("utf8").splitlines())
    if not paths or paths != approved:
        raise ValueError(f"Review {MANIFEST}: {sorted(paths ^ approved)}")
    return paths


def review(root, paths):
    files = {}
    for name in sorted(paths):
        path = root / name
        if (
            not path.is_file()
            or path.resolve() != path.absolute()
            or not path.resolve().is_relative_to(root)
            or path.stat().st_size > 5 * 1024**2
        ):
            raise ValueError(f"Missing, linked or oversized file: {name}")
        data = path.read_bytes()
        files[name] = data
        if path.suffix in BINARY:
            if not data.startswith(b"\x89PNG\r\n\x1a\n" if path.suffix == ".png" else b"\0\0\1\0"):
                raise ValueError(f"Unexpected image: {name}")
            continue
        body = data.decode("utf8")
        if "\0" in body or PRIVATE.search(body):
            raise ValueError(f"Review sensitive content: {name}")
        if path.suffix == ".md":
            for target in LINK.findall(body):
                if target.startswith(("https://", "http://", "#")):
                    continue
                local = posixpath.normpath(
                    posixpath.join(str(PurePosixPath(name).parent), target.split("#")[0])
                )
                if local not in paths and not any(p.startswith(local + "/") for p in paths):
                    raise ValueError(f"Broken link in {name}: {target}")
    return files


def verify(bundle, files):
    with ZipFile(bundle) as archive:
        if sorted(archive.namelist()) != sorted(files):
            raise ValueError("Unexpected archive entries")
        for name, data in files.items():
            if archive.read(name) != data:
                raise ValueError(f"Archive mismatch: {name}")


def export(files, dest):
    dest.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=dest) as tmp:
        bundle = Path(tmp) / "source.zip"
        with ZipFile(bundle, "x", compression=ZIP_DEFLATED) as archive:
            for name, data in files.items():
                archive.writestr(name, data)
        verify(bundle, files)
        digest = hashlib.sha256(bundle.read_bytes()).hexdigest()
        out = dest / f"Pic2Sheet-source-review-{digest[:12]}.zip"
        bundle.replace(out)
        out.with_suffix(".sha256").write_text(f"{digest}  {out.name}\n", encoding="ascii")
        print(f"Working tree only, not a release: {out.name}  SHA256 {digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", action="store_true")
    args = parser.parse_args()
    files = review(ROOT, candidates())
    print(f"Reviewed {len(files)} files, {sum(map(len, files.values()))} bytes")
    if args.zip:
        export(files, ROOT / "dist")
