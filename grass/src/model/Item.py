from __future__ import annotations

import os.path
from enum import Enum
from typing import TYPE_CHECKING

import pygame.image

from src.model.entity import DamageType
from src.utils import get_assets_path

if TYPE_CHECKING:
    from collections.abc import Callable

    from src.model.effects import OnAttackEvent
    from src.model.entity import Entity
    from src.model.player import Player


class EquipSlot(str, Enum):
    LEFT_HAND = "lhand"
    RIGHT_HAND = "rhand"
    HEAD = "head"
    ARMOR = "armor"
    FEET = "feet"
    RING = "ring"


class GenericItem:
    def __init__(
        self,
        id: int,
        name: str,
        description: str,
        value: int,
        useless: bool,
        image: str | None = None,
    ) -> None:
        self.id = id
        self.name = name
        self.description = description
        self.value = value
        self.image = (
            pygame.image.load(os.path.join(get_assets_path(), "items", image))
            if image
            else None
        )
        self.useless = useless
        if self.image is None:
            self.image = pygame.image.load(
                os.path.join(get_assets_path(), "items", "generic.png")
            )

    def __eq__(self, other: object) -> bool:
        if isinstance(other, GenericItem):
            return self.name == other.name and type(self) == type(other)
        return False

    def __hash__(self) -> int:
        return hash((self.name, type(self)))


class Usable(GenericItem):
    def __init__(
        self,
        id: int,
        name: str,
        description: str,
        value: int,
        on_use: Callable[[Player, list[Entity]], None] | None = None,
        image: str | None = None,
        self_use: bool = True,
        skip_turn: bool = False,
        area: bool = False,
        targeted: bool = False,
    ) -> None:
        super().__init__(id, name, description, value, False, image)
        self.self_use = self_use
        self.skip_turn = skip_turn
        self.on_use = on_use
        self.area = area
        self.targeted = targeted

    def get_targets(
        self, player: Player, target: Entity, all_enemies: list[Entity]
    ) -> list[Entity]:
        targets = []
        if self.self_use:
            targets.append(player)
        if self.area:
            targets = targets + all_enemies
        elif self.targeted:
            targets.append(target)

        return targets


class GenericEquip(GenericItem):
    def __init__(
        self,
        id: int,
        name: str,
        description: str,
        slot: EquipSlot,
        value: int,
        image: str | None = None,
        on_equip: Callable[[Player], None] | None = None,
        on_unequip: Callable[[Player], None] | None = None,
        on_take_damage: Callable[[Player, Entity], OnAttackEvent]
        | None = None,
    ) -> None:
        super().__init__(id, name, description, value, False, image)
        self.on_equip = on_equip
        self.on_unequip = on_unequip
        self.on_take_damage = on_take_damage
        self.slot = slot


class GenericWeapon(GenericEquip):
    def __init__(
        self,
        id: int,
        name: str,
        description: str,
        value: int,
        image: str | None = None,
        on_equip: Callable[[Player], None] | None = None,
        on_unequip: Callable[[Player], None] | None = None,
        on_take_damage: Callable[[Player, Entity], OnAttackEvent]
        | None = None,
    ) -> None:
        super().__init__(
            id,
            name,
            description,
            EquipSlot.RIGHT_HAND,
            value,
            image,
            on_equip,
            on_unequip,
            on_take_damage,
        )


class HealingPotion(Usable):
    def __init__(self, id: int, potency: int, value: int) -> None:
        self.potency = potency
        super().__init__(
            id,
            "Healing Potion",
            "heals 20 to player",
            on_use=self._on_use,
            value=value,
            skip_turn=False,
        )

    def _on_use(self, player: Player, targets: list[Entity]) -> None:
        player.heal(self.potency)


class Bomb(Usable):
    def __init__(self, id: int, potency: int, value: int) -> None:
        self.potency = potency
        super().__init__(
            id,
            "Bomb",
            description="Give 10 damage to all enemies",
            value=value,
            skip_turn=True,
            area=True,
            self_use=False,
            on_use=self._on_use,
        )

    def _on_use(self, player: Player, targets: list[Entity]) -> None:
        for target in targets:
            target.apply_damage(player, self.potency, DamageType.FIRE, None)


ITEMS = {
    1:HealingPotion(1,20,25),
    2:HealingPotion(2,50,50),
    3:Bomb(3,5,25),
    4:Bomb(4,10,50)
}
