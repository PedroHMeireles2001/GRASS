from __future__ import annotations

import random
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING

from src.model.attribs import CharacterAttrib
from src.model.effects import EffectEnum
from src.model.entity import DamageType

if TYPE_CHECKING:
    from collections.abc import Callable

    from src.model.classes import CharacterClassEnum
    from src.model.combat import Combat
    from src.model.entity import Entity


class SkillEnum(StrEnum):
    ACCURATE_ATTACK = "accurate_shot"
    RECKLESS_ATTACK = "reckless_attack"
    MAGIC_MISSILE = "magic_missile"
    GUIDED_MAGIC_MISSILE = "guided_magic_missile"
    THUNDER_WAVE = "thunder_wave"
    SLEEP_SONG = "sleep_song"
    HEALING_WORDS = "healing_words"
    CURE_WOUNDS = "cure_wounds"
    DIVINE_SMITH = "divine_smith"


@dataclass(kw_only=True)
class Skill(ABC):
    name: str
    min_level: int
    cost: int
    classes: list[CharacterClassEnum]
    description: str
    enum: SkillEnum
    is_combat: bool = True
    is_targeted: bool = False
    skip_turn: bool = True
    passive: bool = False

    @abstractmethod
    def execute(self, player: Entity, target: Entity, combat: Combat, raw_d20: int | None = None) -> None:
        pass


@dataclass(kw_only=True)
class CallbackSkill(Skill):
    action: Callable[..., None]

    def execute(self, player: Entity, target: Entity, combat: Combat, raw_d20: int | None = None) -> None:
        self.action(player, target, combat, raw_d20=raw_d20)


@dataclass(kw_only=True)
class EffectSkill(Skill):
    effect: EffectEnum
    duration: int
    self_apply: bool = False

    def execute(self, player: Entity, target: Entity, combat: Combat, raw_d20: int | None = None) -> None:
        recipient = player if self.self_apply else target
        recipient.apply_effect(self.effect, self.duration)


class RecklessAttackSkill(Skill):
    def execute(self, player: Entity, target: Entity, combat: Combat, raw_d20: int | None = None) -> None:
        player.apply_effect(EffectEnum.ADVANTAGE, 1)
        player.apply_effect(EffectEnum.VULNERABLE, 1)


def spell_attack(
    player: Entity,
    target: Entity,
    combat: Combat | None = None,
    damage: float = 5,
    damage_type: DamageType = DamageType.MAGICAL,
    raw_d20: int | None = None,
) -> None:
    passed, result, final_damage = player.attack(
        target, spell=True, spell_damage=damage, raw_d20=raw_d20
    )
    if passed:
        target.apply_damage(player, final_damage, damage_type, combat)


def thunder_wave(player: Entity, target: Entity, combat: Combat, raw_d20: int | None = None) -> None:
    if not combat:
        return

    base_damage = 5 + player.get_spell_damage_mod()

    for enemy in combat.enemies:
        damage = base_damage
        result = enemy.attrib_test(CharacterAttrib.CONSTITUTION)
        if result >= player.get_spell_difficult_class():
            damage = base_damage // 2
        else:
            enemy.apply_effect(EffectEnum.STUNNED, 1)
        enemy.apply_damage(player, damage, DamageType.BLUDGEONING, combat)


def attack(
    player: Entity,
    target: Entity,
    combat: Combat | None,
    raw_d20: int | None = None,
    extra_damage: int = 0,
    extra_damage_type: DamageType | None = None,
) -> None:
    passed, result, damage = player.attack(target, raw_d20=raw_d20)
    if passed:
        target.apply_damage(player, damage, player.get_damage_type(), combat)
        if extra_damage > 0 and extra_damage_type:
            target.apply_damage(
                player, extra_damage, extra_damage_type, combat
            )


def sleep_sound(player: Entity, target: Entity, combat: Combat | None, raw_d20: int | None = None) -> None:
    result = random.randint(1, 10) + random.randint(1, 10)
    if result >= target.health:
        target.apply_effect(EffectEnum.STUNNED, 10)
