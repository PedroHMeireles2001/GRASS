from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pygame
import pytest

from src.engine.game_engine import GAME_SCREEN_SIZE, Game
from src.engine.scene.game_options import Options
from src.model.scenario import Scenario

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


@pytest.fixture
def fullscreen_game(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> Iterator[Game]:
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    monkeypatch.setattr(
        Game, "get_options_path", lambda self: tmp_path / "options.json"
    )
    pygame.init()
    try:
        yield Game(Scenario(system_prompt="Test", initial_message="Hello"))
    finally:
        pygame.quit()


def click_fullscreen(options: Options) -> None:
    position = options.fullscreen_toggle.rect.center
    click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position)
    options.handle_events([click], position)


def test_fullscreen_toggle_and_restart(
    fullscreen_game: Game, tmp_path: Path
) -> None:
    game = fullscreen_game
    options = Options(None, game.screen, game)
    assert not options.fullscreen_toggle.is_on
    assert not game.screen.get_flags() & pygame.FULLSCREEN

    click_fullscreen(options)
    assert options.fullscreen_toggle.is_on
    assert game.screen.get_flags() & pygame.FULLSCREEN
    assert options.screen is game.screen
    assert game.screen.get_size() == GAME_SCREEN_SIZE

    pygame.display.quit()
    pygame.display.init()
    restarted = Game(game.scenario)
    options = Options(None, restarted.screen, restarted)
    assert options.fullscreen_toggle.is_on
    assert restarted.screen.get_flags() & pygame.FULLSCREEN

    click_fullscreen(options)
    assert not options.fullscreen_toggle.is_on
    assert not restarted.screen.get_flags() & pygame.FULLSCREEN
    assert restarted.screen.get_size() == GAME_SCREEN_SIZE
    saved = json.loads((tmp_path / "options.local.json").read_text())
    assert saved["fullscreen"] is False


def test_unavailable_fullscreen_restores_window(
    fullscreen_game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_mode = pygame.display.set_mode

    def window_only(size: tuple[int, int], flags: int = 0) -> pygame.Surface:
        if flags & pygame.FULLSCREEN:
            raise pygame.error("Fullscreen unavailable")
        return set_mode(size, flags)

    monkeypatch.setattr(pygame.display, "set_mode", window_only)
    options = Options(None, fullscreen_game.screen, fullscreen_game)
    click_fullscreen(options)
    assert not options.fullscreen_toggle.is_on
    assert fullscreen_game.options["fullscreen"] is False
    assert not fullscreen_game.screen.get_flags() & pygame.FULLSCREEN
