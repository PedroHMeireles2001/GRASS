from __future__ import annotations

import random
from enum import Enum
from typing import TYPE_CHECKING

from src.constants import D20_SIDES
from src.model.attribs import CharacterAttrib
from src.model.effects import EffectEnum
from src.model.entity import Entity, EntityCategory
from src.utils import print_debug

if TYPE_CHECKING:
    from src.model.combat import Combat


class EnemyEnum(str, Enum):
    SKELETON = "skeleton"
    BANDIT = "bandit"
    ZOMBIE = "zombie"
    ANGRY_VILLAGER = "angry_villager"


class Zombie(Entity):
    def __init__(self) -> None:
        super().__init__(
            "zombie.png",
            "Zombie",
            15,
            0,
            8,
            10,
            type=EnemyEnum.ZOMBIE,
            category=EntityCategory.UNDEAD,
            attributes=self._get_attribs(),
        )

    def die(
        self,
        target: Entity | None,
        damage: float,
        combat: Combat | None = None,
    ) -> None:
        result = random.randint(1, D20_SIDES)
        print_debug(
            f"Zumbi tentou reviver e tirou {result} "
            f"precisando tirar {8 + damage}"
        )
        if result <= 8 + damage:
            super().die(target, damage, combat)
        else:
            self.heal(5 + int(damage))
        self.apply_effect(EffectEnum.STUNNED, 1)
        if combat:
            combat.print_text(f"{self.name} revives")

    def _get_attribs(self) -> dict[CharacterAttrib, int]:
        return {
            CharacterAttrib.STRENGTH: 10,
            CharacterAttrib.DEXTERITY: 8,
            CharacterAttrib.CONSTITUTION: 14,
            CharacterAttrib.INTELLIGENCE: 6,
            CharacterAttrib.WISDOM: 8,
            CharacterAttrib.CHARISMA: 6,
        }
