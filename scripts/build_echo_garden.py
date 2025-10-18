#!/usr/bin/env python3
import argparse
import os
from pathlib import Path


def write_file(path: Path, content: str, overwrite: bool):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and not overwrite:
        return
    path.write_text(content, encoding="utf-8")


def scaffold(dest: Path, name: str, package: str, overwrite: bool):
    root = dest / name
    src_dir = root / "src" / package
    tests_dir = root / "tests"
    vscode_dir = root / ".vscode"

    readme = f"""
# Echo Garden

Idle AR terrarium that grows from ambient sound + micro-gestures; breed/share sound-seeds, merge rare variants.

## Run
- Create venv: python -m venv .venv && source .venv/bin/activate
- Install: pip install -r requirements.txt
- Run: python -m {package}.main

## Dev
- Format: black .
- Test: pytest -q
""".strip()

    pyproject = """
[project]
name = "echo-garden"
version = "0.1.0"
description = "Prototype scaffold for Echo Garden"
requires-python = ">=3.10"

[tool.black]
line-length = 100

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
addopts = "-q"
""".strip()

    requirements = """
pygame>=2.5
pytest>=8.0
black>=24.0
numpy>=2.0
sounddevice>=0.4
""".strip()

    gitignore = """
.venv/
__pycache__/
*.pyc
.dist/
.build/
.mypy_cache/
.pytest_cache/
.env
.DS_Store
.vscode/*.log
""".strip()

    init_py = """
__all__ = []
""".strip()

    main_py = f'''"""Stub for sound-reactive growth simulation.
Replace with AR frontend; keep CLI sim for fast iter."""

import time
import random


def run():
    height = 0.0
    print("Echo Garden prototype stub running...")
    for t in range(5):
        noise = random.random()
        height += noise * 0.5
        print(f"Sprout height: {{height:.2f}}")
        time.sleep(0.2)


if __name__ == "__main__":
    run()
'''

    test_smoke = f"""
from {package}.main import run

def test_smoke():
    assert callable(run)
"""

    launch_json = f"""
{{
    "version": "0.2.0",
    "configurations": [
        {{
            "name": "Run {name}",
            "type": "python",
            "request": "launch",
            "program": "${{workspaceFolder}}/src/{package}/main.py",
            "justMyCode": true,
            "env": {{"PYTHONPATH": "${{workspaceFolder}}/src"}}
        }}
    ]
}}
"""

    settings_json = """
{
    "python.defaultInterpreterPath": ".venv/bin/python",
    "python.analysis.extraPaths": ["src"]
}
"""

    extensions_json = """
{
    "recommendations": [
        "ms-python.python",
        "ms-python.vscode-pylance"
    ]
}
"""

    write_file(root / "README.md", readme, overwrite)
    write_file(root / "pyproject.toml", pyproject, overwrite)
    write_file(root / "requirements.txt", requirements, overwrite)
    write_file(root / ".gitignore", gitignore, overwrite)
    write_file(src_dir / "__init__.py", init_py, overwrite)
    write_file(src_dir / "main.py", main_py, overwrite)
    write_file(tests_dir / "test_smoke.py", test_smoke, overwrite)
    write_file(vscode_dir / "launch.json", launch_json, overwrite)
    write_file(vscode_dir / "settings.json", settings_json, overwrite)
    write_file(vscode_dir / "extensions.json", extensions_json, overwrite)

    print(f"Scaffold created at {root}")


def main():
    parser = argparse.ArgumentParser(description="Scaffold Echo Garden project")
    parser.add_argument("--dest", default="games", help="Destination directory")
    parser.add_argument("--name", default="echo_garden", help="Project folder name")
    parser.add_argument("--package", default="echo_garden", help="Python package name")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing files")
    args = parser.parse_args()

    dest = Path(args.dest).resolve()
    scaffold(dest, args.name, args.package, args.overwrite)


if __name__ == "__main__":
    main()
