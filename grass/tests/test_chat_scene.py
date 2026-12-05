from __future__ import annotations

from queue import Queue
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pygame
import pytest
from langchain_core.language_models.fake_chat_models import (
    FakeMessagesListChatModel,
)
from langchain_core.messages import AIMessage

from src.engine.ai.chat import Chat
from src.engine.ai.llm_provider import ProviderName
from src.engine.ai.tools import PlayerToolkit
from src.engine.game_engine import Game
from src.engine.registries import (
    ClassRegistry,
    EnemyRegistry,
    LLMProviderRegistry,
)
from src.engine.scene.chat_scene import ChatScene
from src.engine.scene.combat_scene import CombatScene
from src.engine.scene.game_options import Options
from src.model.attribs import CharacterAttrib
from src.model.classes import CharacterClassEnum
from src.model.combat import Combat, TimedAction
from src.model.entity import DamageType
from src.model.monster import EnemyEnum
from src.model.player import Player
from src.model.race import CharacterRace
from src.model.scenario import Scenario

if TYPE_CHECKING:
    from collections.abc import Iterator


@pytest.fixture
def chat_scene(monkeypatch: pytest.MonkeyPatch) -> Iterator[ChatScene]:
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    try:
        screen = pygame.display.set_mode((900, 560))
        scenario = Scenario(
            system_prompt="Narrate", initial_message="Earlier text\n" * 30
        )
        game = Mock(options={}, player=Mock(), physical_dice_enabled=False)
        game.player.name = "Hero"
        game.player.dead = False
        game.player.to_text.return_value = "Player details"
        yield ChatScene(screen, game, scenario)
    finally:
        pygame.quit()


def test_final_narration_is_visible_after_a_long_history(
    chat_scene: ChatScene, monkeypatch: pytest.MonkeyPatch
) -> None:
    response = "A porta se abre."
    model = FakeMessagesListChatModel(responses=[AIMessage(content=response)])
    monkeypatch.setattr(
        LLMProviderRegistry[ProviderName.OPENAI],
        "provide",
        Mock(return_value=model),
    )
    game = chat_scene.game
    game.chat = Chat("Narrate", "Welcome", game)

    chat_scene.player_input.text.change_text("Abro a porta")
    chat_scene.submit_button.on_click()
    assert chat_scene.waiting_text.visible
    assert not chat_scene.player_input.enabled
    assert game.chat.worker is not None
    game.chat.worker.join(timeout=15)
    assert not game.chat.worker.is_alive()

    chat_scene.update()

    assert not chat_scene.waiting_text.visible
    assert chat_scene.player_input.enabled
    transcript = chat_scene.actual_text
    assert transcript.text.endswith(response)
    assert "".join(word for word, _ in transcript._wrap_text()[-1][0]) == response
    assert transcript.scroll_y == transcript._max_scroll() > 0

    transcript.focused = True
    transcript.update(pygame.event.Event(pygame.MOUSEWHEEL, y=1), (0, 0))
    history_offset = transcript.scroll_y
    transcript.append_text("\nO vento aumenta.")
    assert transcript.scroll_y == history_offset
    assert transcript.scroll_y < transcript._max_scroll()


def test_combat_can_start_after_the_narrator_finishes(
    chat_scene: ChatScene,
) -> None:
    chat = chat_scene.game.chat
    chat.token_queue = Queue()
    chat.is_generating.return_value = False

    chat_scene._submit("Attack")
    chat.is_generating.return_value = True
    chat_scene.wait_combat_confirm(Mock())
    chat_scene.update()
    assert not chat_scene.combat_button.enabled

    chat.is_generating.return_value = False
    chat_scene.update()
    assert chat_scene.combat_button.enabled
    assert not chat_scene.player_input.enabled


def test_narrator_key_can_be_pasted_and_saved_from_options(
    chat_scene: ChatScene, monkeypatch: pytest.MonkeyPatch
) -> None:
    game = chat_scene.game
    game.options["llm_provider"] = ProviderName.OPENAI
    game.options["openai_api_key"] = ""
    options = Options(None, chat_scene.screen, game)
    options.update()
    monkeypatch.setattr("src.engine.ui.text_input.paste_from_clipboard", lambda: " replacement-key ")
    monkeypatch.setattr(pygame.key, "get_mods", lambda: pygame.KMOD_CTRL)

    field = options.txt_openai_key
    field.focus = True
    field.update(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_v), (0, 0))
    options.save_and_exit()

    assert game.options["openai_api_key"] == "replacement-key"
    assert game.options["llm_provider"] == ProviderName.OPENAI
    assert not options.txt_openrouter_key.enabled
    game.save_options.assert_called_once_with()


def test_player_death_ends_adventure_and_allows_a_new_game(
    chat_scene: ChatScene, monkeypatch: pytest.MonkeyPatch
) -> None:
    game = Game(chat_scene.scenario)
    player = Player(
        name="Hero",
        clazz=ClassRegistry[CharacterClassEnum.WARRIOR],
        race=CharacterRace.HUMAN,
        attributes=dict.fromkeys(CharacterAttrib, 10),
        skills=[],
        expertises=[],
    )
    game.start_adventure(player)
    adventure = game.scene
    original_chat = game.chat
    assert isinstance(adventure, ChatScene)

    enemy = EnemyRegistry[EnemyEnum.SKELETON]()
    combat = Combat(game, [enemy], fleeable=True)
    adventure.wait_combat_confirm(combat)
    adventure._submit_combat()
    battle = game.scene
    assert isinstance(battle, CombatScene)

    damage = 1.23456
    player.apply_damage(enemy, damage, DamageType.TRUE, combat)
    enemy.apply_damage(player, damage, DamageType.TRUE, combat)
    battle.update()
    life = f"{player.health:.2f}/{player.max_health}"
    assert battle.life_bar.label is not None
    assert battle.life_bar.label.text == f"Life: {life}"
    enemy_label = battle.enemies_imgs[0].life_bar.label
    assert enemy_label is not None
    assert enemy_label.text == f"Skeleton 8.77/{enemy.max_health}"
    assert f"({life})" in player.to_text()
    adventure._get_player_attribute(["health"])
    assert f"health={player.health:.2f}\n" in adventure.actual_text.text
    assert player.health == player.max_health - damage

    player.apply_damage(enemy, player.health, DamageType.TRUE, combat)
    monkeypatch.setattr(TimedAction, "ready", Mock(return_value=True))
    battle.update()
    assert all(not button.enabled for button in battle.action_buttons)
    battle.update()

    assert game.scene is adventure
    assert adventure.eminent_combat is None
    assert adventure.game_over_text.visible
    assert not adventure.player_input.enabled
    assert adventure.menu_button.enabled
    assert original_chat.worker is None
    adventure.menu_button.on_click()
    assert game.scene is not adventure

    replacement = Mock(spec=Player)
    game.start_adventure(replacement)
    assert game.chat is not original_chat
    assert game.player is replacement


def test_narrator_damage_can_end_an_adventure_outside_combat(
    chat_scene: ChatScene,
) -> None:
    game = chat_scene.game
    game.player = Player(
        name="Hero",
        clazz=ClassRegistry[CharacterClassEnum.WARRIOR],
        race=CharacterRace.HUMAN,
        attributes=dict.fromkeys(CharacterAttrib, 10),
        skills=[],
        expertises=[],
    )
    game.chat.token_queue = Queue()
    game.chat.is_generating.return_value = True
    PlayerToolkit(game).damage_player(game.player.health, DamageType.TRUE)

    chat_scene.update()

    assert chat_scene.game_over_text.visible
    assert not chat_scene.player_input.enabled
    assert not chat_scene.menu_button.enabled
    game.chat.is_generating.return_value = False
    chat_scene.update()
    assert chat_scene.menu_button.enabled
