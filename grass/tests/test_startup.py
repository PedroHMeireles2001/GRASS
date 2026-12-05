from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def test_game_starts_and_exits_on_escape(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[2]
    main = root / "grass" / "src" / "main.py"
    environment = {
        **os.environ,
        "PYTHONPATH": os.pathsep.join(map(str, [root / "grass", root])),
        "SDL_VIDEODRIVER": "dummy",
        "SDL_AUDIODRIVER": "dummy",
        "debug_api_key": "SUA_CHAVE_OPENAI_AQUI",
        "OPENAI_API_KEY": "",
        "PYTHONIOENCODING": "utf-8",
    }
    driver = """
import pygame
import runpy
import sys
from unittest.mock import patch

frame_count = 0
flip = pygame.display.flip
def render_frame():
    global frame_count
    flip()
    frame_count += 1
    if frame_count == 1:
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    if frame_count == 3:
        assert "langchain_classic.agents" not in sys.modules
        escape = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)
        pygame.event.post(escape)

with patch.object(pygame.display, "flip", side_effect=render_frame):
    try:
        runpy.run_path(sys.argv[1], run_name="__main__")
    except SystemExit as exit_request:
        if exit_request.code not in (None, 0):
            raise
    assert frame_count >= 3
"""
    result = subprocess.run(
        [sys.executable, "-B", "-c", driver, str(main)],
        cwd=tmp_path,
        check=False,
        env=environment,
        capture_output=True,
        encoding="utf-8",
        timeout=45,
    )
    assert result.returncode == 0, result.stderr
