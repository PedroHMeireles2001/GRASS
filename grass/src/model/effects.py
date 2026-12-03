import random
from enum import Enum
from typing import Optional, Callable
from abc import ABC, abstractmethod
from pydantic import BaseModel
from src.engine.Registry import BaseRegistry
from src.utils import print_debug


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
        stackable: bool = True
    ):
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

    def on_attack(self, attacker: object, target: object, damage: int) -> Optional['OnAttackEvent']:
        return None

    def on_attacked(self,target:object,attacker: object, passed:bool ,roll_result: int) -> Optional['OnAttackEvent']:
        return None

    def on_damaged(self, target: object, damage: int) -> Optional['OnAttackEvent']:
        return None

    def on_new_turn(self, target: object) -> Optional['OnNewTurnResult']:
        return None

    def on_die(self, target: object, damage: int) -> Optional['OnDieEvent']:
        return None

class CountdownEffect(Effect, metaclass=ABC):
    def __init__(self, name: str, description: str, positive: bool, duration: int = 1):
        super().__init__(name, description, positive, duration)

    def on_new_turn(self, target) -> Optional[OnNewTurnResult]:
        self.duration -= 1
        if self.duration <= 0:
            target.effects.remove(self)

class VulnerableEffect(CountdownEffect):
    def __init__(self, duration: int = 1):
        super().__init__(
            name="Vulnerable",
            description="Attacks against you have advantage.",
            positive=False,
            duration=duration,
            stackable=True
        )

    def on_attacked(self, target, attacker, passed, roll_result):
        advg_result = random.randint(1, 20)
        new_result = max(advg_result, roll_result)
        return OnAttackEvent(new_result=new_result)
        
class AdvantageEffect(CountdownEffect):
    def __init__(self, duration: int = 1):
        super().__init__(
            name="Advantage",
            description="Grants advantage on your next attack.",
            positive=True,
            duration=duration,
            stackable=False
        )

    def on_attack(self, attacker, target, roll_result) -> OnAttackEvent:
        advg_result = random.randint(1, 20)
        new_result = max(advg_result, roll_result)
        return OnAttackEvent(new_result=new_result)

class StunnedEffect(CountdownEffect):
    def __init__(self, duration: int = 1):
        super().__init__(
            name="Stunned",
            description="Skips x turns",
            positive=False,
            duration=duration,
            stackable=True
        )
    def on_new_turn(self, target) -> OnNewTurnResult:
        return OnNewTurnResult(cancelled=True)
    

EffectRegistry = BaseRegistry[Effect]()
EffectRegistry.register("vulnerable", VulnerableEffect())
EffectRegistry.register("advantage", AdvantageEffect())
EffectRegistry.register("stunned", StunnedEffect())