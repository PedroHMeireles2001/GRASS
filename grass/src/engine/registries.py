from __future__ import annotations

from functools import partial
from typing import TYPE_CHECKING

from src.engine.ai.llm_provider import (
    GeminiProvider,
    OllamaProvider,
    OpenAiProvider,
    OpenRouterProvider,
    ProviderName,
)
from src.model.attribs import CharacterAttrib
from src.model.classes import CharacterClass, CharacterClassEnum
from src.model.effects import (
    AdvantageEffect,
    EffectEnum,
    StunnedEffect,
    VulnerableEffect,
)
from src.model.entity import DamageType, Entity
from src.model.items import Bomb, HealingPotion
from src.model.monster import EnemyEnum, Zombie
from src.model.skills import (
    CallbackSkill,
    EffectSkill,
    RecklessAttackSkill,
    SkillEnum,
    attack,
    sleep_sound,
    spell_attack,
    thunder_wave,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from src.engine.ai.llm_provider import LLMProvider
    from src.model.effects import Effect
    from src.model.items import GenericItem
    from src.model.skills import Skill


class BaseRegistry[K, V](dict[K, V]):
    def register(self, item_id: K, item: V) -> None:
        self[item_id] = item


ClassRegistry: BaseRegistry[CharacterClassEnum, CharacterClass] = BaseRegistry(
    {
        CharacterClassEnum.WARRIOR: CharacterClass("Warrior", 100, 100),
        CharacterClassEnum.BARBARIAN: CharacterClass("Barbarian", 120, 80),
        CharacterClassEnum.PALADIN: CharacterClass("Paladin", 80, 120),
        CharacterClassEnum.CLERIC: CharacterClass("Cleric", 80, 120),
        CharacterClassEnum.MAGE: CharacterClass("Mage", 60, 140),
        CharacterClassEnum.BARD: CharacterClass("Bard", 80, 120),
        CharacterClassEnum.ROGUE: CharacterClass("Rogue", 80, 120),
    }
)

ItemRegistry: BaseRegistry[int, GenericItem] = BaseRegistry(
    {
        1: HealingPotion(1, 20, 25),
        2: HealingPotion(2, 50, 50),
        3: Bomb(3, 5, 25),
        4: Bomb(4, 10, 50),
    }
)

EnemyRegistry: BaseRegistry[EnemyEnum, Callable[[], Entity]] = BaseRegistry(
    {
        EnemyEnum.SKELETON: partial(
            Entity,
            name="Skeleton",
            health=10,
            armor=0,
            dodge=10,
            base_damage=10,
            image_str="skeleton.png",
            type=EnemyEnum.SKELETON,
            attributes={
                CharacterAttrib.STRENGTH: 8,
                CharacterAttrib.DEXTERITY: 12,
                CharacterAttrib.CONSTITUTION: 8,
                CharacterAttrib.INTELLIGENCE: 10,
                CharacterAttrib.WISDOM: 10,
                CharacterAttrib.CHARISMA: 6,
            },
        ),
        EnemyEnum.BANDIT: partial(
            Entity,
            name="Bandit",
            health=6,
            armor=5,
            dodge=12,
            base_damage=15,
            image_str="bandit.png",
            type=EnemyEnum.BANDIT,
            attributes={
                CharacterAttrib.DEXTERITY: 14,
                CharacterAttrib.CHARISMA: 12,
            },
        ),
        EnemyEnum.ZOMBIE: Zombie,
        EnemyEnum.ANGRY_VILLAGER: partial(
            Entity,
            name="Angry Villager",
            health=6,
            armor=0,
            dodge=10,
            base_damage=5,
            image_str="villager.png",
            type=EnemyEnum.ANGRY_VILLAGER,
            attributes={},
        ),
    }
)

EffectRegistry: BaseRegistry[EffectEnum, Effect] = BaseRegistry(
    {
        EffectEnum.VULNERABLE: VulnerableEffect(),
        EffectEnum.ADVANTAGE: AdvantageEffect(),
        EffectEnum.STUNNED: StunnedEffect(),
    }
)

LLMProviderRegistry: BaseRegistry[ProviderName, LLMProvider] = BaseRegistry(
    {
        ProviderName.GEMINI: GeminiProvider(),
        ProviderName.OPENAI: OpenAiProvider(),
        ProviderName.OPENROUTER: OpenRouterProvider(),
        ProviderName.OLLAMA: OllamaProvider(),
    }
)

SkillRegistry: BaseRegistry[SkillEnum, Skill] = BaseRegistry(
    (skill.enum, skill)
    for skill in (
        EffectSkill(
            enum=SkillEnum.ACCURATE_ATTACK,
            name="Accurate Attack",
            min_level=1,
            cost=0,
            classes=[CharacterClassEnum.ROGUE, CharacterClassEnum.WARRIOR],
            description="Skip a turn to gain advantage on your next attack.",
            effect=EffectEnum.ADVANTAGE,
            duration=1,
            self_apply=True,
        ),
        RecklessAttackSkill(
            name="Reckless Attack",
            min_level=1,
            cost=0,
            classes=[CharacterClassEnum.BARBARIAN, CharacterClassEnum.WARRIOR],
            description="Your next attack has advantage, but the enemies too",
            is_combat=True,
            skip_turn=False,
            enum=SkillEnum.RECKLESS_ATTACK,
        ),
        CallbackSkill(
            name="Magic Missile",
            min_level=1,
            cost=5,
            classes=[CharacterClassEnum.MAGE],
            description=(
                "Make an attack roll against an enemy using the intelligence "
                "modifier, if you hit, deal 5 + intelligence modifier damage"
            ),
            is_combat=True,
            skip_turn=True,
            action=spell_attack,
            enum=SkillEnum.MAGIC_MISSILE,
        ),
        CallbackSkill(
            name="Guided Magic Missile",
            min_level=1,
            cost=5,
            classes=[CharacterClassEnum.MAGE],
            description="Deal 1 + intelligence modifier damage without attack",
            is_combat=True,
            skip_turn=True,
            action=lambda player, target, combat, raw_d20=None: target.apply_damage(
                player,
                1 + player.get_spell_damage_mod(),
                DamageType.MAGICAL,
                combat,
            ),
            enum=SkillEnum.GUIDED_MAGIC_MISSILE,
        ),
        CallbackSkill(
            name="Healing Words",
            min_level=1,
            cost=5,
            classes=[
                CharacterClassEnum.BARD,
                CharacterClassEnum.CLERIC,
                CharacterClassEnum.PALADIN,
            ],
            is_combat=True,
            description="Cure 20 + spell mod life",
            action=lambda player, target, combat, raw_d20=None: player.heal(
                20 + player.get_spell_damage_mod()
            ),
            enum=SkillEnum.HEALING_WORDS,
        ),
        CallbackSkill(
            name="Cure wounds",
            min_level=1,
            cost=10,
            classes=[
                CharacterClassEnum.BARD,
                CharacterClassEnum.CLERIC,
                CharacterClassEnum.PALADIN,
                CharacterClassEnum.MAGE,
            ],
            is_combat=True,
            description="Cure 50 + spell mod life. Skips turn",
            action=lambda player, target, combat, raw_d20=None: player.heal(
                50 + player.get_spell_damage_mod()
            ),
            enum=SkillEnum.CURE_WOUNDS,
        ),
        CallbackSkill(
            name="Divine Smith",
            min_level=1,
            cost=10,
            classes=[CharacterClassEnum.PALADIN],
            description="Attack and Give 5 sacred damage if pass",
            is_combat=True,
            skip_turn=True,
            action=lambda player, target, combat, raw_d20=None: attack(
                player,
                target,
                combat,
                raw_d20=raw_d20,
                extra_damage=5,
                extra_damage_type=DamageType.SACRED,
            ),
            enum=SkillEnum.DIVINE_SMITH,
        ),
        CallbackSkill(
            name="Thunder Wave",
            min_level=1,
            cost=10,
            classes=[CharacterClassEnum.MAGE, CharacterClassEnum.BARD],
            description=(
                "deal 5 + intelligence modifier damage to all enemies. "
                "everyone makes a constitution test, if they fail, they are "
                "stunned, if pass, take half of damage"
            ),
            is_combat=True,
            skip_turn=True,
            action=thunder_wave,
            enum=SkillEnum.THUNDER_WAVE,
        ),
        CallbackSkill(
            name="Sleep song",
            min_level=1,
            cost=10,
            classes=[CharacterClassEnum.BARD],
            description=(
                "roll two d10s, if the result is greater than or equal to the "
                "target's total health, they will be stunned for 10 rounds"
            ),
            action=sleep_sound,
            enum=SkillEnum.SLEEP_SONG,
        ),
    )
)
