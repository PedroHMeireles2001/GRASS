"""Open the last runnable GRASS revision from an isolated directory."""

from io import BytesIO
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


if __name__ == "__main__":
    workspace = Path(__file__).resolve().parents[1]
    archive = subprocess.check_output(
        [
            "git", "archive", "--format=zip", "bf8d529", "assets",
            "src/__init__.py", "src/constants.py", "src/engine",
            "src/main.py", "src/model", "src/utils.py",
        ],
        cwd=workspace,
    )
    with TemporaryDirectory(prefix="GRASS-vscode-") as temporary_path:
        snapshot = Path(temporary_path)
        with ZipFile(BytesIO(archive)) as files:
            files.extractall(snapshot)

        source = snapshot / "src"
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(snapshot)
        environment.setdefault("debug_api_key", "")
        subprocess.run(
            [sys.executable, "-B", str(source / "main.py")],
            cwd=source,
            env=environment,
            check=True,
        )
