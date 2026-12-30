"""Verifica que el candado automático (.claude/hooks/guardian.py) bloquee lo que debe."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
GUARDIAN = ROOT / ".claude" / "hooks" / "guardian.py"


def run_guardian(tool: str, tool_input: dict) -> int:
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(ROOT))
    r = subprocess.run(
        [sys.executable, str(GUARDIAN)],
        input=json.dumps({"tool_name": tool, "tool_input": tool_input}),
        capture_output=True, text=True, env=env,
    )
    return r.returncode


@pytest.mark.parametrize("path", [
    "app/services/granulometry.py",
    "C:\\Users\\cmc\\krushrock-ai\\app\\services\\equipment_models.py",
    "casos_validacion_aggflow.json",
    "tests/casos_validacion_reales.json",
    "CLAUDE.md",
    ".claude/AUTORIZO_NUCLEO.txt",
])
def test_bloquea_edicion_de_protegidos(path: str) -> None:
    assert run_guardian("Edit", {"file_path": path}) == 2


def test_permite_edicion_normal() -> None:
    assert run_guardian("Edit", {"file_path": "app/services/recommender.py"}) == 0


@pytest.mark.parametrize("cmd", [
    "git push --force origin main",
    "git reset --hard HEAD~1",
    "sed -i s/a/b/ app/services/granulometry.py",
    "echo x > tests/casos_validacion_reales.json",
    "echo si > .claude/AUTORIZO_NUCLEO.txt",
])
def test_bloquea_comandos_peligrosos(cmd: str) -> None:
    assert run_guardian("Bash", {"command": cmd}) == 2


@pytest.mark.parametrize("cmd", ["git status", "grep Stream app/services/granulometry.py"])
def test_permite_comandos_de_lectura(cmd: str) -> None:
    assert run_guardian("Bash", {"command": cmd}) == 0
