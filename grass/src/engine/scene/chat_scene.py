from __future__ import annotations

import pygame
import queue
import time
from typing import TYPE_CHECKING

from src.engine.scene.base_scene import Scene
from src.engine.scene.combat_scene import CombatScene
from src.engine.ui.action_button import Button
from src.engine.ui.image_transform_strategy import ColorInverter
from src.engine.ui.simple_text import SimpleText
from src.engine.ui.static_image import StaticImage
from src.engine.ui.text_area import TextAreaShow
from src.engine.ui.text_input import TextInput
from src.utils import (
    format_display_value,
    get_center_x,
    get_default_font,
    typewriter_sound,
    log_to_session,
)

if TYPE_CHECKING:
    from collections.abc import Callable


    from src.engine.game_engine import Game
    from src.engine.scene.scene_element import SceneElement
    from src.model.combat import Combat
    from src.model.scenario import Scenario


class ChatScene(Scene):
    def __init__(
        self, screen: pygame.Surface, game: Game, scenario: Scenario
    ) -> None:

        self.game = game
        self.screen = screen
        self.saving_mode = False
        self.scenario = scenario
        # Inject physical dice mode awareness into Gemini DM context
        if getattr(self.game, "physical_dice_enabled", False):
            if hasattr(self.game, "chat") and hasattr(self.game.chat, "system_prompt"):
                if "Physical Dice Mode" not in self.game.chat.system_prompt:
                    self.game.chat.system_prompt += (
                        "\n\n[SYSTEM DIRECTIVE: Physical Dice Mode is ENABLED. "
                        "The player is using real physical tabletop dice. "
                        "Prompt the player to roll physical dice for attribute checks, skill tests, and saving throws during narrative choices.]"
                    )

        initial_text = ""
        if hasattr(self.game, "chat") and self.game.chat and isinstance(self.game.chat.history, list):
            for i, msg in enumerate(self.game.chat.history):
                role = msg.get("role")
                parts = msg.get("parts", [])
                text_content = "".join(part.get("text", "") for part in parts)

                if i == 0 and role == "user":
                    initial_text += f"DM:\n{text_content}\n"
                elif role == "user":
                    initial_text += f"{self.game.player.name}:\n{text_content}\n"
                elif role == "model" or role == "assistant":
                    initial_text += f"DM:\n{text_content}\n"
        else:
            initial_text = f"DM:\n{scenario.initial_message}\n"



        self.actual_text: TextAreaShow = TextAreaShow(
            text=initial_text,
            position=(20, screen.get_height() // 2),
            width=screen.get_width() - 20 - 12,
            height=(screen.get_height() // 2) - 75,
        )
        self.player_input: TextInput = TextInput(
            position=(24, screen.get_height() - 50),
            width=screen.get_width() - 300,
            on_submit=self._submit,
        )
        self.waiting_text = SimpleText(
            "Aguardando o Mestre...", 24, self.player_input.position
        )
        self.waiting_text.visible = False
        self.game_over_text = SimpleText(
            "Fim de jogo. Seu personagem morreu.",
            20,
            self.player_input.position,
        )
        self.game_over_text.visible = False
        menu_label = SimpleText("Voltar ao menu", 18, (0, 0), (0, 0, 0))
        self.menu_button = Button(
            position=(
                screen.get_width() - menu_label.rect.width - 48,
                self.player_input.position[1],
            ),
            text=menu_label,
            background_color=(255, 255, 255),
            image=None,
            hover_transform_strategy=ColorInverter(),
            click_function=game.main_menu,
        )
        self.menu_button.visible = self.menu_button.enabled = False

        self.submit_button = Button(
            position=(screen.get_width() - 200, screen.get_height() - 50),
            text=SimpleText("Submit!", 24, (0, 0), (0, 0, 0)),
            background_color=(255, 255, 255),
            image=None,
            hover_transform_strategy=ColorInverter(),
            click_function=lambda: self._submit(self.player_input.text.text),
        )

        self.combat_button = Button(
            position=(
                get_center_x(
                    screen, get_default_font(24).size("Enter Combat!")[0]
                ),
                screen.get_height() - 50,
            ),
            text=SimpleText("Enter Combat!", 24, (0, 0), (0, 0, 0)),
            background_color=(255, 255, 255),
            image=None,
            hover_transform_strategy=ColorInverter(),
            click_function=self._submit_combat,
        )
        self.combat_button.visible = False
        self.combat_button.enabled = False
        self.eminent_combat: Combat | None = None
        self.last_sound_time = 0
        self.sound_cooldown = 0.08
        btn_save = Button(
            image=None,
            text=SimpleText("Save", 18, (0, 0), (255, 255, 255)),
            background_color=(50, 50, 150),
            position=(screen.get_width() - 100, 20),
            click_function=self._save_game
        )

        btn_options = Button(
            image=None,
            text=SimpleText("Options", 18, (0, 0), (255, 255, 255)),
            background_color=(100, 100, 100),
            position=(screen.get_width() - 250, 20),
            click_function=self._open_options
        )

        btn_sheet = Button(
            image=None,
            text=SimpleText("Sheet", 18, (0, 0), (255, 255, 255)),
            background_color=(150, 50, 50),
            position=(screen.get_width() - 665, 20),
            click_function=self._toggle_char_sheet
        )

        self.btn_options, self.btn_sheet, self.btn_save = btn_options, btn_sheet, btn_save
        super().__init__(None, screen, game)

        self.commands: dict[str, Callable[[list[str]], None]] = {
            "get_player_status": self._get_player_attribute,
            "player": lambda args: self._put_text(
                f"\nSystem:\n{self.game.player.to_text(markdown=False)}"
            ),
            "quit": self._quit,
            "exit": self._quit,
            "save": self._manual_save,
        }

    def _get_player_attribute(self, args: list[str]) -> None:
        if len(args) <= 0:
            self._put_text("\nSystem:\nArgumentos inválidos!\n")
            return
        attr = args[0].lower()
        if not hasattr(self.game.player, attr):
            self._put_text(f"\nSystem:\nAtributo {attr} não encontrado!\n")
            return
        value = format_display_value(getattr(self.game.player, attr))
        self._put_text(f"\nSystem:\n{attr}={value}\n")

    def _open_options(self):
        from src.engine.scene.game_options import Options
        self.game.change_scene(Options(None, self.screen, self.game))

    def _toggle_char_sheet(self):
        if hasattr(self, 'char_sheet'):
            self.char_sheet.toggle()

    def _save_game(self) -> None:
        if self.game.chat.is_generating():
            self._put_text("\n[Sistema] Aguarde a resposta antes de salvar.\n")
            return
        self._put_text("\n[Sistema] Digite o nome do arquivo e pressione Enter.\n")
        self.saving_mode = True
        self.player_input.visible = self.player_input.enabled = True
        self.player_input.focus = True
        pygame.key.start_text_input()

    def _manual_save(self, args: list[str]) -> None:
        saved = self.game.save_session()
        self._put_text("\n[Sistema] Jogo salvo.\n" if saved else "\n[Sistema] Falha ao salvar.\n")

    def _quit(self, args: list[str]) -> None:
        self.game.main_menu()

    def build_scene(self, game: Game) -> list[SceneElement]:
        from src.engine.ui.CharacterSheetPanel import CharacterSheetPanel
        self.char_sheet = CharacterSheetPanel(game.player, (self.screen.get_width(), 0), self.screen)
        return [
            StaticImage(
                relative_path="chat.png",
                size=(400, 400),
                position=(get_center_x(self.screen, 400), 0),
                circle_radius=200,
            ),
        ] + [
            self.submit_button,
            self.player_input,
            self.actual_text,
            self.combat_button,
            self.waiting_text,
            self.game_over_text,
            self.menu_button,
            self.btn_options, self.btn_sheet, self.btn_save, self.char_sheet,
        ]

    def wait_combat_confirm(self, combat: Combat) -> None:
        self.eminent_combat = combat

    def _submit_combat(self) -> None:
        if (
            self.eminent_combat is None
            or self.waiting_text.visible
            or self.game.player.dead
        ):
            return

        self.game.change_scene(
            CombatScene(
                game=self.game, screen=self.screen, combat=self.eminent_combat
            )
        )

    def _hide_input(self) -> None:
        self.submit_button.visible = False
        self.submit_button.enabled = False
        self.player_input.visible = False
        self.player_input.enabled = False

    def _show_input(self) -> None:
        self.submit_button.visible = True
        self.submit_button.enabled = True
        self.player_input.visible = True
        self.player_input.enabled = True

    def _show_game_over(self) -> None:
        self._hide_input()
        self._clear_combat_confirmation()
        self.waiting_text.visible = False
        self.game_over_text.visible = True
        self.menu_button.visible = True
        self.menu_button.enabled = not self.game.chat.is_generating()

    def _clear_combat_confirmation(self) -> None:
        self.combat_button.visible = self.combat_button.enabled = False
        self.eminent_combat = None

    def _put_text(self, text: str, *, scroll_to_end: bool = False) -> None:
        current_time = time.time()
        self.actual_text.append_text(text, scroll_to_end=scroll_to_end)

        if current_time - self.last_sound_time > self.sound_cooldown:
            typewriter_sound()
            self.last_sound_time = current_time

    def _submit(self, text: str) -> None:
        text = text.strip()
        if not text:
            return
        if getattr(self, 'saving_mode', False):
            if self.game.save_session(text):
                self._put_text(f"\n[System: Game saved as '{text}']\n")
            else:
                self._put_text(f"\n[System: Failed to save game!]\n")
            if self.game.player and self.game.player.dead:
                self._hide_input()
            self.saving_mode = False
            self.player_input.text_str = ""
            return


        if (
            self.game.player.dead
            or self.waiting_text.visible
            or self.eminent_combat is not None
            or self.game.chat.is_generating()
        ):
            return
        self.player_input.text.change_text("")
        if text.startswith("/"):
            args = text.split(" ")
            if args[0][1:] not in self.commands:
                self._put_text(
                    f"\nSystem:\nComando {args[0][1:]} não encontrado\n"
                )
                return
            cmd = self.commands[args[0][1:]]
            cmd(args[1:])

        else:
            self._put_text(
                f"\n{self.game.player.name}:\n{text}\nDM:\n",
                scroll_to_end=True,
            )
            log_to_session(f"PLAYER ({self.game.player.name}): {text}")
            self._submit_to_narrator(text)

    def _submit_to_narrator(self, text: str) -> None:
        self._hide_input()
        self.waiting_text.visible = True
        self.game.chat.submit(text)

    def update(self) -> None:
        super().update()

        chat = self.game.chat
        tokens: list[str] = []
        while True:
            try:
                event = chat.token_queue.get_nowait()
                if isinstance(event, str):
                    tokens.append(event)
                else:
                    self.wait_combat_confirm(event)
            except queue.Empty:
                break

        if tokens:
            self._put_text("".join(tokens))

        if self.game.player and self.game.player.dead:
            self._show_game_over()
            return

        if (
            self.waiting_text.visible
            and not chat.is_generating()
            and chat.token_queue.empty()
        ):
            self.waiting_text.visible = False
            if isinstance(chat.history, list) and chat.history and chat.history[-1]["role"] == "model":
                log_to_session("DM: " + chat.history[-1]["parts"][0]["text"])
            if self.eminent_combat is None:
                self._show_input()
            else:
                self.combat_button.visible = True
                self.combat_button.enabled = True

    def end_combat(self) -> None:
        if self.eminent_combat is None:
            return
        if self.game.player and self.game.player.dead:
            self._show_game_over()
            return
        result = self.eminent_combat.result
        self._clear_combat_confirmation()
        self._put_text("\nDM:\n", scroll_to_end=True)
        self._submit_to_narrator(
            f"event:combat_ended\nVictory:{result.victory!s}"
            f"\nPlayer Fled:{result.player_flee!s}"
            f"\nEnemies Flee: {len(result.enemies_flee)}"
            f"\nPlayer Kills: {result.kills}"
            f"\nTotal Enemies: {len(result.enemies)}"
        )
