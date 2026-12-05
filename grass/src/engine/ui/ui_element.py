from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from src.engine.scene.scene_element import SceneElement

if TYPE_CHECKING:
    import pygame


class UIElement(SceneElement, ABC):
    def __init__(
        self, image: pygame.Surface | None, position: tuple[int, int]
    ) -> None:
        super().__init__()
        self.image = image
        self.position = position
        self.rect = (
            self.image.get_rect(topleft=position) if self.image else None
        )
        self.enabled = True
        self.hovered = False

    def render(self, surface: pygame.Surface) -> None:
        if self.visible and self.image is not None:
            self.rect.topleft = self.position
            surface.blit(self.image, self.position)

    def set_image(self, image: pygame.Surface) -> None:
        self.image = image
        self.rect = self.image.get_rect(topleft=self.position)

    @abstractmethod
    def update(
        self, event: pygame.event.Event, mouse_position: tuple[int, int]
    ) -> None:
        pass
