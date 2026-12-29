from zipfile import ZipFile

import pytest

from scripts.check_public import export, review, verify


def test_snapshot(tmp_path):
    (tmp_path / "README.md").write_text("[doc](doc.md)", encoding="utf8")
    doc = tmp_path / "doc.md"
    doc.write_text("demo", encoding="utf8")
    names = {"README.md", "doc.md"}
    files = review(tmp_path, names)
    export(files, tmp_path / "dist")
    archive = next((tmp_path / "dist").glob("*.zip"))
    verify(archive, files)
    with ZipFile(archive, "w") as out:
        for name in names:
            out.writestr(name, "changed")
    with pytest.raises(ValueError, match="mismatch"):
        verify(archive, files)
    with ZipFile(archive, "a") as out:
        out.writestr("../unexpected", b"x")
    with pytest.raises(ValueError, match="entries"):
        verify(archive, files)
    doc.write_text("ghp_" + "x" * 32)
    with pytest.raises(ValueError, match="sensitive"):
        review(tmp_path, names)
    doc.unlink()
    with pytest.raises(ValueError, match="Missing"):
        review(tmp_path, names)
    with pytest.raises(ValueError, match="Broken link"):
        review(tmp_path, {"README.md"})
