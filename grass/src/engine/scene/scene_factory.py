from __future__ import annotations

import os.path
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

import pygame

from src.engine.registries import ClassRegistry, SkillRegistry
from src.engine.scene.chat_scene import ChatScene
from src.engine.scene.combat_scene import CombatScene
from src.engine.scene.main_menu import MainMenu
from src.model.attribs import CharacterAttrib
from src.model.classes import CharacterClassEnum
from src.model.combat import Combat
from src.model.entity import Entity
from src.model.player import Player
from src.model.race import CharacterRace
from src.model.scenario import DEBUG_SCENARIO
from src.utils import get_assets_path

if TYPE_CHECKING:
    from src.engine.game_engine import Game
    from src.engine.scene.base_scene import Scene


class SceneFactory(ABC):
    @abstractmethod
    def construct(self, game: Game) -> Scene:
        pass


class MainScene(SceneFactory):
    def construct(self, game: Game) -> Scene:
        return MainMenu(None, game.screen, game)


class ChatSceneFactory(SceneFactory):
    def construct(self, game: Game) -> Scene:
        return ChatScene(game.screen, game, scenario=DEBUG_SCENARIO)


class CombatSceneFactory(SceneFactory):
    def construct(self, game: Game) -> Scene:
        player = Player(
            name="DEBUG",
            race=CharacterRace.ELF,
            clazz=ClassRegistry[CharacterClassEnum.WARRIOR],
            skills=list(SkillRegistry.values()),
            attributes={
                CharacterAttrib.STRENGTH: 10,
                CharacterAttrib.DEXTERITY: 10,
                CharacterAttrib.CONSTITUTION: 10,
                CharacterAttrib.INTELLIGENCE: 10,
                CharacterAttrib.WISDOM: 10,
                CharacterAttrib.CHARISMA: 10,
            },
        )
        combat = Combat(
            player=player,
            enemies=[
                Entity(
                    name="DEBUG ENEMY",
                    health=10,
                    dodge=10,
                    armor=0,
                    base_damage=10,
                    image=pygame.image.load(
                        os.path.join(
                            get_assets_path(), "entities", "skeleton.png"
                        )
                    ),
                ),
                Entity(
                    name="DEBUG ENEMY",
                    health=10,
                    dodge=10,
                    armor=0,
                    base_damage=10,
                    image=pygame.image.load(
                        os.path.join(
                            get_assets_path(), "entities", "skeleton.png"
                        )
                    ),
                ),
            ],
        )
        return CombatScene(game.screen, game, combat)
