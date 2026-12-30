"""Guardián de KrushRock: convierte las reglas de CLAUDE.md y WORKFLOW.md en candados.

Claude Code ejecuta este script ANTES de cada edición de archivo o comando de terminal.
Si devuelve código 2, la acción se bloquea y el motivo le llega al agente.

Qué bloquea:
  1. Editar archivos protegidos (núcleo del motor, casos de validación, reglas del proyecto),
     salvo que exista el archivo .claude/AUTORIZO_NUCLEO.txt, que solo crea Marcelo a mano.
  2. Guardar (commit), fusionar (merge) o subir (push) si la suite de tests no pasa entera.
  3. Comandos destructivos: push forzado, reset --hard, clean -f, rm -rf.

Solo usa la librería estándar de Python, para que funcione igual en Windows y Linux.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys

# Archivos que el agente no puede modificar sin autorización expresa de Marcelo
PROTECTED = [
    "app/services/granulometry.py",
    "app/services/equipment_models.py",
    "casos_validacion_aggflow.json",
    "tests/casos_validacion_reales.json",
    "claude.md",
    "requisitos.md",
    "plan_maestro.md",
    ".claude/settings.json",
    ".claude/hooks/guardian.py",
]
AUTH_FILE = "autorizo_nucleo.txt"

EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
SHELL_TOOLS = {"Bash", "PowerShell"}

# Formas de modificar un archivo desde la terminal
SHELL_WRITE_PATTERNS = [
    r"sed\s+-i", r"\bmv\b", r"\bcp\b", r"\brm\b", r"\bdel\b", r"\btee\b", r"\btruncate\b",
    r"set-content", r"add-content", r"out-file", r"remove-item", r"move-item",
    r"copy-item", r"rename-item", r"git\s+(checkout|restore|rm|mv)\b",
    r"open\([^)]*['\"][wa]",
]

DESTRUCTIVE = [
    (r"\bgit\b[^;&|]*\bpush\b[^;&|]*(--force|\s-f\b|\s\+\S)", "push forzado"),
    (r"\bgit\b[^;&|]*\breset\b[^;&|]*--hard", "git reset --hard"),
    (r"\bgit\b[^;&|]*\bclean\b[^;&|]*-[a-z]*f", "git clean -f"),
    (r"\brm\s+-[a-z]*r[a-z]*f|\brm\s+-[a-z]*f[a-z]*r", "rm -rf"),
    (r"remove-item[^;&|]*-recurse", "Remove-Item -Recurse"),
]

GIT_SAVE = re.compile(r"\bgit\b[^;&|]*\b(commit|push|merge)\b")


def norm(path: str) -> str:
    """Normaliza rutas de Windows y Linux para compararlas."""
    return path.replace("\\", "/").lower()


def project_dir(data: dict) -> str:
    return os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()


def authorized(root: str) -> bool:
    return os.path.exists(os.path.join(root, ".claude", "AUTORIZO_NUCLEO.txt"))


def block(reason: str) -> None:
    sys.stderr.write("BLOQUEADO por el guardián de KrushRock: " + reason + "\n")
    sys.exit(2)


def protected_hit(text: str) -> str | None:
    t = norm(text)
    for p in PROTECTED:
        if t.endswith(p) or ("/" + p) in t or t == p:
            return p
    return None


def check_edit(data: dict, root: str) -> None:
    ti = data.get("tool_input", {})
    path = norm(ti.get("file_path") or ti.get("notebook_path") or "")
    if path.endswith(AUTH_FILE):
        block("solo Marcelo puede crear o modificar el archivo de autorización.")
    hit = protected_hit(path)
    if hit and not authorized(root):
        block(
            f"'{hit}' es un archivo protegido. No lo modifiques. Si la tarea lo exige, "
            "detente, anota en MEMORY.md qué cambio necesitas y por qué, y sigue con otra tarea."
        )


def run_tests(root: str) -> None:
    try:
        r = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"],
            cwd=root, capture_output=True, text=True, timeout=280,
        )
    except subprocess.TimeoutExpired:
        block("la suite de tests tardó demasiado; no se guarda ni se sube nada.")
    if r.returncode != 0:
        tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-15:])
        block(
            "la suite de tests NO está verde, así que no se permite commit, merge ni push.\n"
            "Corrige el error o revierte el cambio. Últimas líneas de pytest:\n" + tail
        )


def check_shell(data: dict, root: str) -> None:
    cmd = data.get("tool_input", {}).get("command", "") or ""
    low = norm(cmd)

    if AUTH_FILE in low:
        block("solo Marcelo puede crear o modificar el archivo de autorización.")

    for pattern, name in DESTRUCTIVE:
        if re.search(pattern, low):
            block(f"comando destructivo ({name}). Está prohibido en este proyecto.")

    hit = protected_hit_in_command(low)
    if hit and not authorized(root):
        for pattern in SHELL_WRITE_PATTERNS:
            if re.search(pattern, low):
                block(f"el comando parece modificar '{hit}', que es un archivo protegido.")
        if re.search(r">\s*['\"]?\S*" + re.escape(hit), low):
            block(f"el comando escribe sobre '{hit}', que es un archivo protegido.")

    m = GIT_SAVE.search(low)
    if m and "--abort" not in low and "--dry-run" not in low:
        run_tests(root)


def protected_hit_in_command(low: str) -> str | None:
    for p in PROTECTED:
        if p in low:
            return p
    return None


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)  # entrada inesperada: no bloquear
    root = project_dir(data)
    tool = data.get("tool_name", "")
    if tool in EDIT_TOOLS:
        check_edit(data, root)
    elif tool in SHELL_TOOLS:
        check_shell(data, root)
    sys.exit(0)


if __name__ == "__main__":
    main()
