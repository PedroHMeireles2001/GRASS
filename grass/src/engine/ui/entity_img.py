from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from src.engine.ui.progress_bar import Bar
from src.engine.ui.ui_element import UIElement
from src.utils import format_display_value

if TYPE_CHECKING:
    from collections.abc import Callable

    from src.model.entity import Entity


class EntityImg(UIElement):
    def __init__(
        self,
        entity: Entity,
        position: tuple[int, int],
        on_click: Callable[[Entity], None] | None,
    ) -> None:
        super().__init__(entity.image, position)
        self.entity = entity
        self.previous_life = entity.health
        self.on_click = on_click
        self.life_bar = Bar(
            position=self.rect.midbottom,
            max_progress=entity.max_health,
            initial_progress=entity.health,
            label_str=self._life_label(),
            label_top=False,
            width=100,
        )
        self.targeted = False

    def update(
        self, event: pygame.event.Event, mouse_position: tuple[int, int]
    ) -> None:
        super().update(event, mouse_position)
        if self.previous_life != self.entity.health:
            self.previous_life = self.entity.health
            self._update_life()
        if event is None:
            return
        if (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(mouse_position)
            and not self.entity.dead
        ):
            if self.on_click:
                self.on_click(self.entity)

    def render(self, surface: pygame.Surface) -> None:
        super().render(surface)
        self.life_bar.render(surface)
        if self.targeted:
            pygame.draw.rect(surface, (255, 255, 255), self.rect, width=1)
        if self.entity.dead:
            pygame.draw.rect(surface, (255, 0, 0), self.rect, width=1)

    def _life_label(self) -> str:
        entity = self.entity
        return (
            f"{entity.name} {format_display_value(entity.health)}"
            f"/{entity.max_health}"
        )

    def _update_life(self) -> None:
        self.life_bar.change_label(self._life_label(), False)
        self.life_bar.progress = self.entity.health
