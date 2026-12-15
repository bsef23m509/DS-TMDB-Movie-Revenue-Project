"""Collect TMDB data, execute the notebook with this Python, and save its outputs."""

import subprocess
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent


def execute(folder=ROOT):
    path = folder / "movie_revenue.ipynb"
    notebook = nbformat.reads(path.read_text(encoding="utf-8-sig"), as_version=4)

    client = NotebookClient(
        notebook,
        timeout=900,
        kernel_name="python3",
        resources={"metadata": {"path": str(folder)}},
    )
    client.execute()

    # Preserve measured observations in the Markdown below the corresponding result.
    for cell, following in zip(notebook.cells, notebook.cells[1:]):
        if cell.cell_type != "code" or following.cell_type != "markdown":
            continue

        following.source = following.source.split("\n\n**Run observation**")[0]
        lines = [
            line
            for output in cell.outputs
            if output.output_type == "stream" and output.name == "stdout"
            for line in output.text.strip().splitlines()
            if line.strip()
        ]

        if lines:
            following.source += "\n\n**Run observation**\n\n" + "  \n".join(lines[-2:])

    temp = path.with_suffix(".tmp")
    nbformat.write(notebook, temp)
    temp.replace(path)


if __name__ == "__main__":
    result = subprocess.run([sys.executable, "collect.py", *sys.argv[1:]], cwd=ROOT)
    if result.returncode:
        raise SystemExit(result.returncode)

    execute()
    print("Finished. Open movie_revenue.ipynb and results/report.md.")
