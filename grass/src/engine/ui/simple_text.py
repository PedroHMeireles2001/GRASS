from __future__ import annotations

from typing import TYPE_CHECKING

from src.engine.ui.ui_element import UIElement
from src.utils import get_default_font

if TYPE_CHECKING:
    import pygame


class SimpleText(UIElement):
    def update(
        self, event: pygame.event.Event, mouse_position: tuple[int, int]
    ) -> None:
        pass

    def __init__(
        self,
        text: str,
        size: int,
        position: tuple[int, int],
        text_color: tuple[int, int, int] = (255, 255, 255),
    ) -> None:
        self.font = get_default_font(size)
        self.text = text
        self.text_color = text_color
        self.image = self.font.render(self.text, True, self.text_color)
        self.position = position
        super().__init__(self.image, self.position)

    def render(self, surface: pygame.Surface) -> None:
        if self.visible:
            surface.blit(self.image, self.position)

    def change_text(self, text: str) -> None:
        self.text = text
        self.image = self.font.render(text, True, self.text_color)
