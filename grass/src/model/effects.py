from __future__ import annotations

import random
from abc import ABC
from enum import StrEnum
from typing import TYPE_CHECKING

from pydantic import BaseModel

from src.constants import D20_SIDES

if TYPE_CHECKING:
    from src.model.entity import Entity


class EffectEnum(StrEnum):
    ADVANTAGE = "advantage"
    VULNERABLE = "vulnerable"
    STUNNED = "stunned"


class CancellableEvent(BaseModel):
    cancelled: bool = True


class OnNewTurnResult(CancellableEvent):
    pass


class OnDieEvent(CancellableEvent):
    pass


class EventResult(BaseModel):
    new_result: int


class OnAttackEvent(BaseModel):
    new_result: int
    cancelled: bool = False


class Effect(ABC):
    def __init__(
        self,
        name: str,
        description: str,
        positive: bool,
        duration: int = 1,
        stackable: bool = True,
    ) -> None:
        # Atributos de estado do efeito
        self.name = name
        self.description = description
        self.positive = positive
        self.duration = duration
        self.stackable = stackable

    def on_apply(self, target: object) -> None:
        pass

    def on_unapply(self, target: object) -> None:
        pass

    def on_attack(
        self, attacker: object, target: object, damage: int
    ) -> OnAttackEvent | None:
        return None

    def on_attacked(
        self, target: object, attacker: object, passed: bool, roll_result: int
    ) -> OnAttackEvent | None:
        return None

    def on_damaged(self, target: object, damage: int) -> OnAttackEvent | None:
        return None

    def on_new_turn(self, target: object) -> OnNewTurnResult | None:
        return None

    def on_die(self, target: object, damage: int) -> OnDieEvent | None:
        return None


class CountdownEffect(Effect):
    def on_new_turn(self, target: Entity) -> OnNewTurnResult | None:
        self.duration -= 1
        if self.duration <= 0:
            target.effects.remove(self)


class VulnerableEffect(CountdownEffect):
    def __init__(self, duration: int = 1) -> None:
        super().__init__(
            name="Vulnerable",
            description="Attacks against you have advantage.",
            positive=False,
            duration=duration,
            stackable=True,
        )

    def on_attacked(
        self, target: Entity, attacker: Entity, passed: bool, roll_result: int
    ) -> OnAttackEvent:
        advantage_roll = random.randint(1, D20_SIDES)
        new_result = max(advantage_roll, roll_result)
        return OnAttackEvent(new_result=new_result)


class AdvantageEffect(Effect):
    def __init__(self, duration: int = 1) -> None:
        super().__init__(
            name="Advantage",
            description="Grants advantage on your next attack.",
            positive=True,
            duration=duration,
            stackable=False,
        )

    def on_attack(
        self, attacker: Entity, target: Entity, roll_result: int
    ) -> OnAttackEvent:
        attacker.remove_effect(self)
        advantage_roll = random.randint(1, D20_SIDES)
        new_result = max(advantage_roll, roll_result)
        return OnAttackEvent(new_result=new_result)


class StunnedEffect(CountdownEffect):
    def __init__(self, duration: int = 1) -> None:
        super().__init__(
            name="Stunned",
            description="Skips x turns",
            positive=False,
            duration=duration,
            stackable=True,
        )

    def on_new_turn(self, target: Entity) -> OnNewTurnResult:
        return OnNewTurnResult(cancelled=True)
