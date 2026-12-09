"""Validate JSON structure, Python syntax, and academic integrity of Colab notebooks."""

from __future__ import annotations

import ast
import json
from pathlib import Path

from appsentry.config import PROJECT_ROOT


def test_all_notebooks_valid_python_and_no_pretrained_models() -> None:
    nb_paths = sorted((PROJECT_ROOT / "notebooks").glob("*.ipynb"))
    assert len(nb_paths) == 4

    for nb_path in nb_paths:
        data = json.loads(nb_path.read_text(encoding="utf-8"))
        assert data["nbformat"] == 4
        code_cells = [c for c in data["cells"] if c["cell_type"] == "code"]
        assert len(code_cells) >= 3

        for idx, cell in enumerate(code_cells):
            src = "".join(cell["source"])
            assert "download_models" not in src, f"Forbidden download_models() in {nb_path.name}"
            # Strip IPython bang commands (!pip ...) before ast.parse
            cleaned = "\n".join(
                line for line in src.splitlines() if not line.lstrip().startswith("!")
            )
            ast.parse(cleaned, filename=f"{nb_path.name}:cell_{idx}")
