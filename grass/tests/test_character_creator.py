from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pygame
import pytest

from src.engine.scene import character_creator
from src.engine.scene.character_creator import CharacterCreator
from src.model.attribs import CharacterAttrib

if TYPE_CHECKING:
    from collections.abc import Iterator


@pytest.fixture
def creator(monkeypatch: pytest.MonkeyPatch) -> Iterator[CharacterCreator]:
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pygame.init()
    try:
        scene = CharacterCreator.__new__(CharacterCreator)
        scene.screen = pygame.Surface((1920, 1080))
        scene.game = SimpleNamespace(physical_dice_enabled=False)
        scene.re_rolls = 3
        scene.rolled_atribs = [8, 9, 10, 11, 12, 13]
        scene.dice_assignments = {}
        scene.selected_attribs = {}
        scene.reroll_button = Mock()
        scene.dice_animation = SimpleNamespace(temp_result_str="")
        scene.attrib_radio_button = scene._build_scene_attribs(scene.screen)
        scene.elements = list(scene.attrib_radio_button)
        scene._update_attrib_checklist()
        monkeypatch.setattr(scene, "_start_dice_animation", Mock())
        yield scene
    finally:
        pygame.quit()


@pytest.mark.parametrize("assigned_columns", [(), (0,), (0, 1)])
def test_reroll_refreshes_pool_and_assignments(
    creator: CharacterCreator,
    monkeypatch: pytest.MonkeyPatch,
    assigned_columns: tuple[int, ...],
) -> None:
    attribute = CharacterAttrib.STRENGTH
    for index in assigned_columns:
        creator._set_selected_attribs(
            index, attribute, creator.rolled_atribs[index]
        )
    rolls = [13, 14, 15, 16, 17, 18]
    monkeypatch.setattr(character_creator, "roll_attribs", lambda: rolls[:])
    elements = creator.elements

    creator._reroll()

    assert creator.elements is elements
    assert creator.rolled_atribs == rolls
    assert creator.re_rolls == 2
    assert creator.dice_animation.temp_result_str == f"Rolled: {rolls}"
    headers = [
        element.text for element in creator.elements
        if getattr(element, "is_checklist", False)
        and "Pool:" in element.text
    ]
    assert headers == ["Attributes (Pool: 13, 14, 15, 16, 17, 18):"]
    for index, group in enumerate(creator.attrib_radio_button):
        assert group.label.text == f"Dado: {rolls[index]}"
    assert creator.dice_assignments == {
        index: (attribute, rolls[index]) for index in assigned_columns
    }
    expected = {attribute: rolls[0]} if assigned_columns == (0,) else {}
    assert creator.selected_attribs == expected

    creator.attrib_radio_button[-1].on_change(None, CharacterAttrib.DEXTERITY)
    assert creator.selected_attribs[CharacterAttrib.DEXTERITY] == rolls[-1]


@pytest.mark.parametrize("physical_dice,remaining", [(False, 0), (True, 3)])
def test_reroll_does_not_roll_when_unavailable(
    creator: CharacterCreator,
    monkeypatch: pytest.MonkeyPatch,
    physical_dice: bool,
    remaining: int,
) -> None:
    creator.game.physical_dice_enabled = physical_dice
    creator.re_rolls = remaining
    original_rolls = creator.rolled_atribs[:]
    roll = Mock()
    monkeypatch.setattr(character_creator, "roll_attribs", roll)

    creator._reroll()

    roll.assert_not_called()
    assert creator.rolled_atribs == original_rolls
    assert creator.re_rolls == remaining
    if physical_dice:
        assert creator.show_physical_modal
