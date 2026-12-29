"""Refresh the JSON Schema used by both entry points."""

import json
from pathlib import Path

from pic2sheet import Template

path = Path(__file__).resolve().parents[1] / "packages/contracts/template.schema.json"
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(
    json.dumps(Template.model_json_schema(), ensure_ascii=False, indent=2) + "\n",
    encoding="utf8",
    newline="\n",
)
