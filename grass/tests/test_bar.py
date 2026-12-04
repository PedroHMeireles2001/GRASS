import pygame
import pytest

from src.engine.ui.Bar import Bar


@pytest.mark.parametrize("progress,filled_columns", [(0, 0), (1, 5), (4, 20)])
def test_bar_renders_progress_relative_to_its_maximum(progress, filled_columns):
    surface = pygame.Surface((30, 10))
    surface.fill("black")
    bar = Bar((3, 2), width=20, height=5, initial_progress=progress, max_progress=4)
    bar.render(surface)

    # Sample the interior so the outline is excluded from the measurement.
    for column in range(1, 19):
        color = "white" if column < filled_columns else "black"
        assert surface.get_at((3 + column, 4)) == pygame.Color(color)
