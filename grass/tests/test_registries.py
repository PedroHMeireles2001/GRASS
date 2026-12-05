from unittest.mock import Mock, patch

from src.engine.ai.llm_provider import ProviderName
from src.engine.ai.tools import PlayerToolkit, UseSkill
from src.engine.registries import (
    ClassRegistry,
    EffectRegistry,
    EnemyRegistry,
    ItemRegistry,
    LLMProviderRegistry,
    SkillRegistry,
)
from src.engine.scene.character_creator import CharacterCreator
from src.model.classes import CharacterClassEnum
from src.model.effects import EffectEnum
from src.model.monster import EnemyEnum
from src.model.skills import SkillEnum


def test_registries_cover_the_public_identifiers() -> None:
    assert set(ClassRegistry) == set(CharacterClassEnum)
    assert set(EffectRegistry) == set(EffectEnum)
    assert set(EnemyRegistry) == set(EnemyEnum)
    assert set(LLMProviderRegistry) == set(ProviderName)
    assert set(SkillRegistry) == set(SkillEnum)
    assert all(skill.enum == key for key, skill in SkillRegistry.items())
    assert all(item.id == key for key, item in ItemRegistry.items())


def test_accurate_attack_grants_advantage_on_the_next_attack() -> None:
    skill = SkillRegistry[UseSkill(skill="accurate_shot").skill]
    assert set(skill.classes) == {
        CharacterClassEnum.WARRIOR,
        CharacterClassEnum.ROGUE,
    }
    assert skill.cost == 0
    assert skill.skip_turn

    attacker = EnemyRegistry[EnemyEnum.SKELETON]()
    target = EnemyRegistry[EnemyEnum.SKELETON]()
    skill.execute(attacker, target, Mock())
    assert not target.effects
    assert attacker.effects[0] is not EffectRegistry[EffectEnum.ADVANTAGE]
    attacker.effects[0].on_new_turn(attacker)
    winning_roll = 18
    with patch("random.randint", side_effect=[1, winning_roll, 1]):
        assert attacker.attack(target)[1] == winning_roll
        assert not attacker.effects
        assert attacker.attack(target)[1] < winning_roll


def test_toolkit_lists_items_added_to_the_registry() -> None:
    toolkit = PlayerToolkit(game=Mock())
    with patch.dict(ItemRegistry):
        toolkit.create_new_item("Copper Coin", "Tarnished coin", 1, True)
        item_id = max(ItemRegistry)
        assert ItemRegistry[item_id].name == "Copper Coin"
        assert f"ID: {item_id}, NAME Copper Coin" in toolkit.consult_items("")


def test_creator_selects_a_single_skill_by_registry_key() -> None:
    creator = CharacterCreator.__new__(CharacterCreator)
    creator.skills_radio_button = Mock()
    creator._set_selected_class(None, CharacterClassEnum.ROGUE)
    options = creator.skills_radio_button.set_options.call_args.args[0]
    [(label, skill_id)] = options
    creator._set_selected_skills(None, skill_id)
    assert [SkillRegistry[key].name for key in creator.selected_skills] == [
        label
    ]
