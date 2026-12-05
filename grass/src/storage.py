import re
from pathlib import Path, PureWindowsPath


def data_path(directory: str, filename: str, suffix: str) -> Path:
    if not re.fullmatch(r"[\w -]+\.[a-zA-Z]+", filename):
        raise ValueError("Nome de arquivo inválido.")
    name = PureWindowsPath(filename)
    root = Path(directory)
    path = root / filename
    if (name.is_reserved() or name.suffix.lower() != suffix or
            path.is_symlink() or root.resolve() != Path.cwd().resolve() / directory):
        raise ValueError("Destino de arquivo inválido.")
    return path
