#!/usr/bin/env python3
import argparse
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
# Thumb Labyrinth

One-finger, infinite micro-mazes; 5-second rooms, variable loot drops, async races, trap-builder mode.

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
name = "thumb-labyrinth"
version = "0.1.0"
description = "Prototype scaffold for Thumb Labyrinth"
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

    main_py = f'''"""Maze generator + 5s room timer stub.
Replace with touch input + renderer later."""

import time
import random


def gen_room(seed: int):
    random.seed(seed)
    return [[1 if random.random() < 0.2 else 0 for _ in range(8)] for _ in range(8)]


def run():
    print("Thumb Labyrinth prototype stub running...")
    room = gen_room(seed=42)
    for row in room:
        print("".join("#" if c else "." for c in row))
    print("Room ends in 5s...")
    time.sleep(1)


if __name__ == "__main__":
    run()
'''

    test_smoke = f"""
from {package}.main import gen_room

def test_smoke():
    r = gen_room(1)
    assert len(r) == 8 and len(r[0]) == 8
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
    parser = argparse.ArgumentParser(description="Scaffold Thumb Labyrinth project")
    parser.add_argument("--dest", default="games", help="Destination directory")
    parser.add_argument("--name", default="thumb_labyrinth", help="Project folder name")
    parser.add_argument("--package", default="thumb_labyrinth", help="Python package name")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing files")
    args = parser.parse_args()

    dest = Path(args.dest).resolve()
    scaffold(dest, args.name, args.package, args.overwrite)


if __name__ == "__main__":
    main()
