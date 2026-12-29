"""Run Windows checks in a synced environment with web dependencies installed."""

import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree

from check_public import ROOT, candidates, review


def run(*args, cwd=ROOT, capture=False):
    print("+", *args, flush=True)
    return subprocess.run(
        args, cwd=cwd, check=True, stdout=subprocess.PIPE if capture else None
    ).stdout


def passed(report, required):
    cases = report.findall(".//testcase")
    names = {case.get("name") for case in cases}
    if (
        not cases
        or required - names
        or any(report.findall(f".//{tag}") for tag in ("skipped", "error", "failure"))
    ):
        raise ValueError(f"Missing or unsuccessful tests: {required - names}")
    print(f"{len(cases)} passed, no skips")


def main():
    paths = candidates()
    review(ROOT, paths)
    targets = sorted(p for p in paths if p.endswith(".py") or p == "pyproject.toml")
    scanned = run("ruff", "check", "--show-files", *targets, capture=True)
    if not targets or {Path(p) for p in scanned.decode().splitlines()} != {
        ROOT / p for p in targets
    }:
        raise ValueError("Unexpected Ruff coverage")
    print(f"Reviewed {len(paths)} public files and {len(targets)} Ruff targets")
    run("ruff", "check", *targets)
    run("ruff", "format", "--check", *targets)
    run(sys.executable, "scripts/check_models.py")
    run("npm.cmd", "--prefix", "apps/web", "run", "build")
    js = run(
        "node",
        "--experimental-strip-types",
        "--test",
        "--test-reporter=junit",
        "tests/*.test.mjs",
        cwd=ROOT / "apps/web",
        capture=True,
    )
    passed(
        ElementTree.fromstring(js),
        {
            "shared template preserves field IDs, aliases and defaults",
            "invalid imports are rejected before replacing the editor",
            "batch limits and case insensitive duplicate check",
        },
    )
    report = ROOT / ".local/pytest.xml"
    report.parent.mkdir(exist_ok=True)
    run(sys.executable, "-m", "pytest", "-q", "tests", "--junitxml", report)
    passed(
        ElementTree.parse(report),
        {
            "test_real_skill_and_http",
            "test_installed_cli_discovery",
            "test_workbook_import_and_preview",
            "test_snapshot",
            "test_schema",
            "test_extract",
            "test_text_safe",
            "test_reject",
        },
    )
    run(sys.executable, "scripts/build_skill.py", "--verify")


if __name__ == "__main__":
    main()
