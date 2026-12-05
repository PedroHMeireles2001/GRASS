from pathlib import Path
from unittest.mock import Mock

import pygame
import pytest

from src.engine.game_engine import Game
from src.engine.ai.chat import Chat
from src.engine.ai.llm_provider import GeminiProvider
from src.engine.scene.chat_scene import ChatScene
from src.model.attribs import CharacterAttrib
from src.model.classes import CharacterClassEnum
from src.engine.registries import ClassRegistry
from src.model.combat import Combat
from src.model.entity import DamageType
from src.model.monster import EnemyEnum
from src.engine.registries import EnemyRegistry
from src.model.player import Player
from src.model.race import CharacterRace
from src.model.scenario import Scenario
from src.storage import data_path
from src.utils import format_display_value


@pytest.mark.parametrize("filename", ["../x.json", "sub/x.json", "C:/x.json", "a.py", "CON.json", "a:x.json"])
def test_save_filename_validation(filename: str) -> None:
    with pytest.raises(ValueError):
        data_path("saves", filename, ".json")


def test_gemini_requires_its_own_key(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        GeminiProvider().provide({"api_key": "dummy-openai"})


def test_session_round_trip_and_death(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    pygame.init()
    scenario = Scenario(system_prompt="Narrador {JSON}", initial_message="Olá")
    player = Player("Hero", ClassRegistry[CharacterClassEnum.WARRIOR], CharacterRace.HUMAN,
                    dict.fromkeys(CharacterAttrib, 10), [], [])
    player.give_item(1, 2)
    game = Game(scenario, player)
    scene = ChatScene(game.screen, game, scenario)
    game.change_scene(scene)
    scene.game.chat.token_queue.put('{"stats":{"hp":-9999,"gold":9999}}')
    scene.update()
    assert player.health > 0 and player.gold == 0
    assert format_display_value(1.234) == "1.23"
    enemy = EnemyRegistry[EnemyEnum.SKELETON]()
    combat = Combat(game, [enemy], True)
    player.apply_damage(enemy, player.health, DamageType.TRUE, combat)
    combat.update()
    player.rest()
    assert player.health == 0 and player.dead
    assert combat.log == ["Defeat!"] and not combat.can_player_act
    scene._save_game()
    scene._submit("hero")
    assert (tmp_path / "saves" / "hero.json").exists()
    assert game.load_session("hero.json")
    assert game.player.dead and game.player.inventory == {1: 2}
    assert game.scenario == scenario and game.chat.history[0]["parts"][0]["text"] == "Olá"


def test_narrator_executor_and_reply(monkeypatch: pytest.MonkeyPatch) -> None:
    from langchain_openai import ChatOpenAI
    from src.engine.registries import LLMProviderRegistry

    client = ChatOpenAI(model="test", api_key="test")
    monkeypatch.setattr(LLMProviderRegistry["openai"], "provide", lambda options: client)
    game = Mock(options={"llm_provider": "openai"}, player=None)
    chat = Chat("Narrador {JSON}", "Início", game)
    executor = chat._build_executor()
    assert executor.tools
    chat.agent_executor = Mock(invoke=Mock(return_value={"output": "O portão abriu."}))
    chat.submit("Abro o portão.")
    chat.worker.join(timeout=5)
    assert chat.token_queue.get_nowait() == "O portão abriu."
    assert chat.history[-1]["role"] == "model"
