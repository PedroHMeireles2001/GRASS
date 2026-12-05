from __future__ import annotations

import os.path
import random
from abc import ABC, abstractmethod
from copy import deepcopy
from enum import Enum
from typing import TYPE_CHECKING

import pygame.image

from src.constants import D20_SIDES, IMAGE_SIZE
from src.model.attribs import CharacterAttrib, fill_missing_attribs
from src.utils import (
    format_display_value,
    get_assets_path,
    get_mod,
    print_debug,
)

if TYPE_CHECKING:
    from src.model.combat import Combat
    from src.model.effects import Effect, EffectEnum
    from src.model.monster import EnemyEnum


class EntityCategory(str, Enum):
    HUMANOID = "humanoid"
    UNDEAD = "undead"


class DamageType(str, Enum):
    FIRE = ("fire",)
    COLD = ("cold",)
    ELECTRIC = "electric"
    POISON = "poison"
    CORROSIVE = "corrosive"
    SLASHING = "slashing"
    BLUDGEONING = ("bludgeoning",)
    PIERCING = ("piercing",)
    MAGICAL = "magical"
    PSYCHIC = "psychic"
    SACRED = ("sacred",)
    PROFANE = ("profane",)
    TRUE = "true"


class Damageable(ABC):
    @abstractmethod
    def apply_damage(
        self,
        target: Entity | None,
        damage: float,
        damage_type: DamageType,
        combat: Combat | None = None,
    ) -> None:
        pass

    @abstractmethod
    def die(
        self, target: Entity | None, damage: float, combat: Combat | None
    ) -> None:
        pass

    @abstractmethod
    def heal(self, heal: int) -> None:
        pass


class Entity(Damageable):
    def __init__(
        self,
        image_str: str | None,
        name: str,
        health: int,
        armor: float,
        dodge: int,
        base_damage: int,
        attributes: dict[CharacterAttrib, int],
        type: EnemyEnum | None = None,
        damage_multiplier: dict[DamageType, float] | None = None,
        category: EntityCategory = EntityCategory.HUMANOID,
        crit_multiplier: int = 2,
    ) -> None:
        if damage_multiplier is None:
            damage_multiplier = {}

        self.name = name
        self.crit_multiplier = crit_multiplier
        self.health: float = health
        self.max_health = health
        self.armor = armor
        self.dodge = dodge
        self.effects: list[Effect] = []
        self.damage_multiplier = damage_multiplier
        self.attributes = fill_missing_attribs(attributes.copy())
        self.dead = False
        self.base_damage = base_damage
        self.type = type
        self.category = category
        self.image = None
        if image_str is not None:
            self.image = pygame.transform.scale(
                pygame.image.load(
                    os.path.join(get_assets_path(), "entities", image_str)
                ),
                IMAGE_SIZE,
            )

    def get_spell_difficult_class(self) -> int:
        return 10 + get_mod(self.attributes[CharacterAttrib.INTELLIGENCE])

    def attrib_test(self, attrib: CharacterAttrib) -> int:
        return random.randint(1, D20_SIDES) + get_mod(self.attributes[attrib])

    def die(
        self,
        target: Entity | None,
        damage: float,
        combat: Combat | None = None,
    ) -> None:
        self.health = 0
        self.dead = True

    def heal(self, heal: int) -> None:
        if self.dead:
            return
        self.health = min(self.max_health, self.health + heal)

    def clear_negative_effects(self) -> None:
        for effect in [
            effect for effect in self.effects if not effect.positive
        ]:
            self.effects.remove(effect)

    def get_damage_type(self) -> DamageType:
        return DamageType.BLUDGEONING

    def take_turn(self, combat: Combat) -> None:
        skip = self.dead
        for effect in self.effects:
            canceled = effect.on_new_turn(self)
            if canceled:
                skip = True

        self.take_turn_impl(combat, skip)

    def remove_effect(self, effect_obj: Effect) -> None:
        if effect_obj in self.effects:
            effect_obj.on_unapply(self)
            self.effects.remove(effect_obj)

    def take_turn_impl(self, combat: Combat, skip: bool) -> None:
        if skip:
            return
        player = combat.game.player
        combat.print_text(f"{self.name} is attacking {player.name}")
        passed, result, damage = self.attack(player)
        combat.print_text(
            f"{self.name} rolled {result}"
            if result != D20_SIDES
            else f"{self.name} rolled a critical!"
        )
        if passed and damage > 0:
            combat.delayed_action(
                text=(
                    f"{self.name} deals {format_display_value(damage)} damage "
                    f"to {player.name}"
                ),
                action=lambda: player.apply_damage(
                    self, damage, self.get_damage_type(), combat
                ),
            )

    def apply_damage(
        self,
        target: Entity | None,
        damage: float,
        damage_type: DamageType,
        combat: Combat | None = None,
    ) -> None:
        if self.dead:
            return
        if damage_type in self.damage_multiplier:
            damage *= self.damage_multiplier[damage_type]
        if target is not None:
            for effect in self.effects:
                result_event = effect.on_damaged(self, damage)
                if result_event is None:
                    continue
                if result_event.cancelled:
                    return
                if result_event.new_result:
                    damage = result_event.new_result

        self.health -= damage
        if self.health <= 0:
            self.die(target, damage, combat)

    def calculate_damage(self, damage: float) -> float:
        damage = damage * (100 / (100 + self.armor))
        return damage

    def apply_effect(self, effect: EffectEnum, duration: int) -> bool:
        from src.engine.registries import EffectRegistry

        effect_obj = EffectRegistry[effect]
        # 1️⃣ Verifica se o efeito já existe
        for active_effect in self.effects:
            if active_effect.name == effect_obj.name:
                if active_effect.stackable:
                    active_effect.duration += duration
                    return True
                return False

        # 2️⃣ Caso não exista, cria nova instância
        new_effect = deepcopy(effect_obj)
        new_effect.duration = duration

        self.effects.append(new_effect)

        # 3️⃣ Aplica efeito
        if new_effect.on_apply:
            new_effect.on_apply(self)

        return True

    def initiative(self) -> int:
        return random.randint(1, D20_SIDES) + get_mod(self.dodge)

    def get_damage(self) -> float:
        return self.base_damage + get_mod(
            self.attributes[CharacterAttrib.STRENGTH]
        )

    def attacked(self, attacker: Entity, passed: bool, result: int) -> int:
        for effect in self.effects:
            print_debug(f"Efeito: {effect.name} - Attacked {self.name}")
            result_event = effect.on_attacked(self, attacker, passed, result)
            if result_event is None:
                continue
            if result_event.cancelled:
                return 0
            if result_event.new_result:
                result = result_event.new_result
        return result

    def get_attack_mod(self, spell: bool = False) -> int:
        return get_mod(
            self.attributes[
                CharacterAttrib.DEXTERITY
                if not spell
                else CharacterAttrib.INTELLIGENCE
            ]
        )

    def get_spell_damage_mod(self) -> int:
        return get_mod(self.attributes[CharacterAttrib.INTELLIGENCE])

    def attack(
        self,
        target: Entity,
        spell: bool = False,
        spell_damage: float = 0,
        spell_damage_type: DamageType = DamageType.MAGICAL,
        raw_d20: int | None = None,
    ) -> tuple[bool, int, float]:
        roll = max(1, min(D20_SIDES, raw_d20)) if raw_d20 is not None else random.randint(1, D20_SIDES)
        result = roll + self.get_attack_mod(
            spell=spell
        )
        for effect in self.effects.copy():
            result_event = effect.on_attack(self, target, result)
            if result_event is None:
                continue
            if result_event.cancelled:
                return False, 0, 0
            if result_event.new_result:
                result = result_event.new_result

        passed = result >= target.dodge or roll == D20_SIDES

        result = target.attacked(self, passed, result)
        passed = result >= target.dodge or roll == D20_SIDES
        damage = 0
        if passed:
            damage = (
                spell_damage + self.get_spell_damage_mod()
                if spell
                else self.get_damage()
            ) * (self.crit_multiplier if roll == D20_SIDES else 1)
            damage = target.calculate_damage(damage)
        return passed, result, damage
