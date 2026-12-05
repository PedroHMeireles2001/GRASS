from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pygame


class SceneElement(ABC):
    def __init__(self) -> None:
        self.visible = True

    @abstractmethod
    def render(self, screen: pygame.Surface) -> None:
        pass

    @abstractmethod
    def update(
        self,
        event: pygame.event.Event | None,
        mouse_position: tuple[int, int],
    ) -> None:
        pass
