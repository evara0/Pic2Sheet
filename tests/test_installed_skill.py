import importlib.util
from pathlib import Path
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "skill_launcher", ROOT / "skills/workbuddy/pic2sheet/scripts/run.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_installed_cli_discovery(tmp_path):
    import winreg

    executable = tmp_path / "engine" / "pic2sheet.exe"
    executable.parent.mkdir()
    executable.touch()
    with (
        patch.object(winreg, "OpenKey", return_value=MagicMock()),
        patch.object(winreg, "QueryValueEx", return_value=(str(tmp_path), winreg.REG_SZ)),
    ):
        assert module.installed_cli() == executable
        executable.unlink()
        assert module.installed_cli() is None
