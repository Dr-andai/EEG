"""Convenience launcher: starts the FastAPI backend with uvicorn."""

import subprocess
import sys
from pathlib import Path


def main():
    backend_dir = Path(__file__).parent / "backend"
    subprocess.run(
        [sys.executable, "-m", "uvicorn", "main:app", "--reload", "--port", "8000"],
        cwd=backend_dir,
    )


if __name__ == "__main__":
    main()
