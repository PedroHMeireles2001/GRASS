from __future__ import annotations

import time
from typing import TYPE_CHECKING

from pydantic import BaseModel

from src.model.monster import EnemyEnum

if TYPE_CHECKING:
    from collections.abc import Callable

    from src.engine.game_engine import Game
    from src.model.entity import Entity


class CombatResult(BaseModel):
    victory: bool
    player_flee: bool
    kills: int
    enemies_flee: list[EnemyEnum]
    enemies: list[EnemyEnum]


class Combat:
    TURN_DELAY = 1.0  # segundos

    def __init__(
        self, game: Game, enemies: list[Entity], fleeable: bool
    ) -> None:
        self.game = game
        self.enemies: list[Entity] = enemies
        self.fleeable = fleeable
        self.turn_order = self._initiative()
        self.turn_index = 0
        self.flee_prep = False
        self.flee = False
        self.running = True
        self.is_player_turn = False
        self.result = None
        self.last_turn_time = time.time()
        self.log = []
        self.enemies_flee = []

        self.action_queue: list[TimedAction] = []
        self.current_action: TimedAction | None = None

    @property
    def can_player_act(self) -> bool:
        return (
            self.running and self.is_player_turn and not self.game.player.dead
        )

    def print_text(self, text: str, delay: float = 3.0) -> None:
        self.action_queue.append(
            TimedAction(text=text, action=None, delay=delay)
        )

    def delayed_action(
        self,
        action: Callable[[], None],
        text: str | None = None,
        delay: float = 3.0,
    ) -> None:
        self.action_queue.append(
            TimedAction(delay=delay, action=action, text=text)
        )

    def _print_text(self, text: str) -> None:
        self.log.append(text)

    def get_participants(self) -> list[Entity]:
        return [self.game.player] + self.enemies

    def get_active_entity(self) -> Entity:
        return self.turn_order[self.turn_index]

    def update(self) -> None:
        self._check_end()

        # se tiver ação rodando
        current_action = self.current_action
        if current_action:
            if current_action.ready():
                self.current_action = None
                if current_action.action:
                    current_action.action()
                if current_action.text:
                    self._print_text(current_action.text)
                self._check_end()
            return

        # se tiver ações na fila, começa a próxima
        if self.action_queue:
            self.current_action = self.action_queue.pop(0)
            self.current_action.start()
            return

        # se não tem ações, avança turno
        if self.running:
            self._process_turn()

    def end_player_turn(self) -> None:
        self.is_player_turn = False
        self._next_turn()
        self.last_turn_time = time.time()

    def _check_end(self) -> None:
        if not self.running:
            return

        if self.game.player.dead:
            victory = False
        elif not self.get_alives_enemies():
            victory = True
        else:
            return

        self.running = False
        self.is_player_turn = False
        self.current_action = None
        self.action_queue.clear()
        self._print_text("Victory!" if victory else "Defeat!")
        self.delayed_action(lambda: self._end(victory))

    def _end(self, victory: bool, flee: bool = False) -> None:
        self.action_queue.clear()
        self.result = CombatResult(
            player_flee=flee,
            victory=victory,
            enemies_flee=self.enemies_flee,
            enemies=[enemy.type for enemy in self.enemies],
            kills=len([enemy for enemy in self.enemies if enemy.dead]),
        )
        self.running = False
        self.is_player_turn = False
        self.game.back_scene()
        self.game.scene.end_combat()

    def _process_turn(self) -> None:
        active = self.get_active_entity()

        # Turno do jogador → espera UI
        if active == self.game.player:
            self.is_player_turn = True
            return

        # Turno do inimigo → chama take_turn UMA vez
        self.is_player_turn = False
        active.take_turn(self)

        # IMPORTANTE: só avança turno quando TODAS ações acabarem
        self._next_turn()

    def _next_turn(self) -> None:
        self.turn_index += 1
        if self.turn_index >= len(self.turn_order):
            self.turn_index = 0

    def _initiative(self) -> list[Entity]:
        participants = self.get_participants()

        # Calcula iniciativa para cada entidade
        rolls = []
        for entity in participants:
            roll = entity.initiative()
            rolls.append((roll, entity))

        # Ordena do maior para o menor
        rolls.sort(key=lambda x: x[0], reverse=True)

        # Salva apenas as entidades na ordem
        turn_order = [entity for _, entity in rolls]

        return turn_order

    def flee_player(self) -> None:
        if not self.fleeable or not self.can_player_act:
            return
        if self.flee_prep:
            self._end(False, flee=True)
            return
        self.print_text("You get ready to flee")
        self.flee_prep = True
        self.end_player_turn()

    def get_alives_enemies(self) -> list[Entity]:
        return [e for e in self.enemies if not e.dead]


class TimedAction:
    def __init__(
        self,
        delay: float,
        action: Callable[[], None] | None,
        text: str | None,
    ) -> None:
        self.delay = delay
        self.action = action
        self.start_time = None
        self.text = text

    def start(self) -> None:
        self.start_time = time.time()

    def ready(self) -> bool:
        return time.time() - self.start_time >= self.delay
