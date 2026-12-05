from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from src.engine.registries import ClassRegistry, EnemyRegistry
from src.model.attribs import CharacterAttrib
from src.model.classes import CharacterClassEnum
from src.model.combat import Combat, TimedAction
from src.model.entity import DamageType
from src.model.monster import EnemyEnum
from src.model.player import Player
from src.model.race import CharacterRace

if TYPE_CHECKING:
    from src.model.entity import Entity


@pytest.fixture
def player() -> Player:
    return Player(
        name="Hero",
        clazz=ClassRegistry[CharacterClassEnum.WARRIOR],
        race=CharacterRace.HUMAN,
        attributes=dict.fromkeys(CharacterAttrib, 10),
        skills=[],
        expertises=[],
    )


@pytest.fixture
def enemy() -> Entity:
    return EnemyRegistry[EnemyEnum.SKELETON]()


def test_enemy_attack_applies_damage_when_its_queued_action_runs(
    player: Player, enemy: Entity, monkeypatch: pytest.MonkeyPatch
) -> None:
    combat = Combat(Mock(player=player), [enemy], fleeable=True)
    damage = 7.125
    resistance = 0.5
    player.damage_multiplier[enemy.get_damage_type()] = resistance
    monkeypatch.setattr(enemy, "attack", Mock(return_value=(True, 15, damage)))

    enemy.take_turn(combat)

    assert player.health == player.max_health
    hit = combat.action_queue[-1]
    assert hit.text == f"{enemy.name} deals 7.12 damage to {player.name}"
    assert hit.action is not None
    hit.action()
    assert player.health == player.max_health - damage * resistance


@pytest.mark.parametrize("extra_damage", [0, 25])
def test_lethal_hit_stops_combat_and_cannot_be_undone_by_healing(
    player: Player,
    enemy: Entity,
    monkeypatch: pytest.MonkeyPatch,
    extra_damage: int,
) -> None:
    game = Mock(player=player)
    combat = Combat(game, [enemy], fleeable=True)
    combat.is_player_turn = True
    queued_action = Mock()
    combat.delayed_action(queued_action)

    player.apply_damage(
        enemy, player.health + extra_damage, DamageType.TRUE, combat
    )
    player.heal(player.max_health)
    player.rest()
    assert player.dead
    assert player.health == 0
    assert not combat.can_player_act

    monkeypatch.setattr(TimedAction, "ready", Mock(return_value=True))
    combat.update()
    assert combat.log[-1] == "Defeat!"
    combat.update()
    combat.update()

    queued_action.assert_not_called()
    assert combat.result is not None
    assert not combat.result.victory
    assert not combat.result.player_flee
    game.back_scene.assert_called_once_with()
    game.scene.end_combat.assert_called_once_with()
