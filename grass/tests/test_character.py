import pytest

from src.model import attribs
from src.model.attribs import CharacterAttrib
from src.model.classes import CLASS_FACTORY, CharacterClassEnum


def test_roll_attribs_drops_the_lowest_die_from_each_group(monkeypatch):
    dice = iter([6, 1, 4, 3, 2, 5, 2, 2])

    def roll(low, high):
        assert (low, high) == (1, 6)
        return next(dice)

    monkeypatch.setattr(attribs.random, "randint", roll)
    assert attribs.roll_attribs(2) == [13, 9]


def test_fill_missing_attribs_preserves_chosen_scores(monkeypatch):
    scores = [12, 13, 14, 15, 16, 17]
    monkeypatch.setattr(attribs, "roll_attribs", lambda: scores)
    result = attribs.fill_missing_attribs({CharacterAttrib.DEXTERITY: 8})

    assert result == {
        CharacterAttrib.STRENGTH: 12,
        CharacterAttrib.DEXTERITY: 8,
        CharacterAttrib.CONSTITUTION: 14,
        CharacterAttrib.INTELLIGENCE: 15,
        CharacterAttrib.WISDOM: 16,
        CharacterAttrib.CHARISMA: 17,
    }


@pytest.mark.parametrize(
    "character_class,constitution,intelligence,life,mana",
    [
        (CharacterClassEnum.WARRIOR, 10, 10, 100, 100),
        (CharacterClassEnum.MAGE, 9, 16, 50, 170),
        (CharacterClassEnum.BARBARIAN, 15, 7, 140, 60),
    ],
)
def test_initial_resources(character_class, constitution, intelligence, life, mana):
    character = CLASS_FACTORY[character_class]
    assert character.get_initial_life(constitution) == life
    assert character.get_initial_mana(intelligence) == mana
