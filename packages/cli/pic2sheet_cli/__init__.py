import json
import sys
from pathlib import Path
from typing import Annotated

import typer
from pic2sheet import Template, run_batch
from pic2sheet.ocr import EXTENSIONS

app = typer.Typer(no_args_is_help=True, pretty_exceptions_enable=False)


@app.command()
def run(
    input: Annotated[Path, typer.Option()],
    template: Annotated[Path, typer.Option()],
    output: Annotated[Path, typer.Option()],
    as_json: bool = typer.Option(False, "--json"),
):
    """处理指定目录的直接子文件，保留每张图的处理状态。"""
    try:
        config = Template.model_validate_json(template.read_text(encoding="utf-8-sig"))
        paths = [p for p in input.iterdir() if p.is_file() and p.suffix.lower() in EXTENSIONS]
        counts = run_batch(paths, config, output)
    except (ValueError, OSError) as exc:
        typer.echo(json.dumps({"error": str(exc)}) if as_json else str(exc), err=True)
        raise typer.Exit(1) from exc
    if as_json:
        sys.stdout.buffer.write(
            (json.dumps({**counts, "output": str(output)}, ensure_ascii=False) + "\n").encode()
        )
    else:
        typer.echo(f"{output} {counts}")


@app.command()
def serve(port: int = 8765):
    """在回环地址提供 PC 工作台。"""
    import uvicorn
    from pic2sheet_server import create_app

    uvicorn.run(create_app(port), host="127.0.0.1", port=port)
