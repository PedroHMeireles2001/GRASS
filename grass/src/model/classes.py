from __future__ import annotations

from enum import Enum

from src.utils import get_mod


class CharacterClassEnum(str, Enum):
    WARRIOR = "warrior"
    PALADIN = "paladin"
    ROGUE = "rogue"
    MAGE = "mage"
    CLERIC = "cleric"
    # DRUID = "druid"
    BARD = "bard"
    # MONK = "monk"
    BARBARIAN = "barbarian"


class CharacterClass:
    def __init__(
        self, name: str, initial_life: int, initial_mana: int
    ) -> None:
        self.name = name
        self.initial_life = initial_life
        self.initial_mana = initial_mana

    def get_initial_life(self, const: int) -> int:
        return self.initial_life + (get_mod(const) * 10)

    def get_initial_mana(self, intelligence: int) -> int:
        return self.initial_mana + (get_mod(intelligence) * 10)
