from __future__ import annotations

from enum import Enum

from src.model.attribs import CharacterAttrib


class CharacterRace(str, Enum):
    HUMAN = "Human"
    ELF = "Elf"
    DWARF = "Dwarf"


def apply_racial_bonuses(
    attributes: dict[CharacterAttrib, int], race: CharacterRace
) -> dict[CharacterAttrib, int]:
    for attribute in CharacterAttrib:
        bonus = RACIAL_ATTRIBUTE_BONUSES.get(race, {}).get(attribute, 0)
        attributes[attribute] = attributes.get(attribute, 0) + bonus
    return attributes


RACIAL_ATTRIBUTE_BONUSES = {
    CharacterRace.HUMAN: {
        CharacterAttrib.STRENGTH: 1,
        CharacterAttrib.DEXTERITY: 1,
        CharacterAttrib.CONSTITUTION: 1,
        CharacterAttrib.INTELLIGENCE: 1,
        CharacterAttrib.WISDOM: 1,
        CharacterAttrib.CHARISMA: 1,
    },
    CharacterRace.ELF: {
        CharacterAttrib.STRENGTH: -1,
        CharacterAttrib.DEXTERITY: 2,
        CharacterAttrib.CONSTITUTION: -1,
        CharacterAttrib.INTELLIGENCE: 1,
        CharacterAttrib.WISDOM: 1,
        CharacterAttrib.CHARISMA: 2,
    },
    CharacterRace.DWARF: {
        CharacterAttrib.STRENGTH: 1,
        CharacterAttrib.CONSTITUTION: 2,
        CharacterAttrib.WISDOM: 1,
    },
}
