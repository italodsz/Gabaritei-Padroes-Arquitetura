"""Executa linters, formatadores, testes Python/JS e demonstração local."""

import os
import shutil
import subprocess
import sys
from pathlib import Path


def main():
    raiz = Path(__file__).resolve().parents[1]
    npm = shutil.which("npm.cmd") or shutil.which("npm")
    if not npm:
        raise SystemExit("Instale Node 22.13+ e npm para executar a suíte JavaScript.")
    venv_bin = str(Path(sys.executable).parent)
    ambiente = {
        **os.environ,
        "PYTHONIOENCODING": "utf-8",
        "PATH": venv_bin + os.pathsep + os.environ.get("PATH", ""),
    }
    comandos = {
        "ruff": [sys.executable, "-m", "ruff", "check", "."],
        "ruff_format": [sys.executable, "-m", "ruff", "format", "--check", "."],
        "eslint": [npm, "run", "lint"],
        "prettier": [npm, "run", "format:check"],
        "pytest": [sys.executable, "-m", "pytest", "-q"],
        "node": [npm, "test"],
        "demo": [sys.executable, "-X", "utf8", "scripts_disciplina/demonstrar.py"],
    }
    falhas = 0
    for nome, comando in comandos.items():
        resultado = subprocess.run(comando, cwd=raiz, env=ambiente)
        print(f"{nome}: exit={resultado.returncode}", flush=True)
        if resultado.returncode != 0:
            falhas += 1
    return int(falhas > 0)


if __name__ == "__main__":
    raise SystemExit(main())
