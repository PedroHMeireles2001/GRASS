from typing import List, Optional, TYPE_CHECKING

import pygame
import pyperclip

from grass.src.engine.ui.TextInput import TextInput
from src.engine.scene.Scene import Scene
from src.engine.scene.SceneElement import SceneElement
from src.engine.ui.Button import Button
from src.engine.ui.ImageTransformStrategy import ColorInverter
from src.engine.ui.RadioButton import RadioButtonGroup
from src.engine.ui.SimpleText import SimpleText
from src.utils import get_center_x, get_default_font
import os

if TYPE_CHECKING:
    from src.engine.Game import Game

class Options(Scene):

    def __init__(self, background: Optional[pygame.Surface],screen: pygame.Surface,game: "Game"):
        self.screen = screen
        self.provider = game.options.get("provider", "openai")
        self.model_name = game.options.get("model_name", "gpt-3.5-turbo")
        self.openai_api_key = game.options.get("openai_api_key", os.getenv("OPENAI_API_KEY", ""))
        self.openrouter_api_key = game.options.get("openrouter_api_key", os.getenv("OPENROUTER_API_KEY", ""))
        self.ollama_base_url = game.options.get("ollama_base_url", "http://localhost:11434")

        self.txt_openai_key = TextInput(
            position=(self.screen.get_width() // 2, self.screen.get_height() // 3),
            width=200,
            height=24,
            initial_text=self.openai_api_key
        )
        self.txt_openrouter_key = TextInput(
            position=(self.screen.get_width() // 2, self.screen.get_height() // 3),
            width=200,
            height=24,
            initial_text=self.openrouter_api_key
        )
        self.rbg_gpt_model = RadioButtonGroup(
                label_str="GPT Model",
                position=(self.screen.get_width() // 2, self.screen.get_height() // 2),
                options=[("gpt-5.2-pro","gpt-5.2-pro"),("gpt-5.2","gpt-5.2"),("gpt-5-mini","gpt-5-mini"),("gpt-5-nano","gpt-5-nano"),("gpt-4.1","gpt-4.1"),("gpt-4o-mini","gpt-4o-mini")],
                on_change=self._set_model_name
            )
        self.rbg_open_source_models = RadioButtonGroup(
                label_str="Open Source Models",
                position=(self.screen.get_width() // 2, self.screen.get_height() // 2),
                options=[("gpt-oss","gpt-oss"),("dolphin3","dolphin3"),("Llama 3.1","llama-3.1"),("Llama 3","llama-3"),("Llama 2.5","llama-2.5"),("Llama 2","llama-2"),("Falcon 180B","falcon-180b"),("Falcon 40B","falcon-40b")],
                on_change=self._set_model_name
            )
        
        self.rgb_provider = RadioButtonGroup(
                label_str="LLM Provider",
                position=(24,self.screen.get_height() // 2 + 150),
                options=[("OpenAI","openai"),("Ollama","ollama"),("OpenRouter","openrouter")],
                on_change=self._set_provider
            )
        super().__init__(background,screen,game)


    def colar(self):
        self.api_key = pyperclip.paste()
        text = f"API Key: {self.api_key if self.api_key else 'No API Key'}"
        self.api_key_text.change_text(text)

    def _set_model_name(self,previous,model):
        self.model_name = model
    
    def _set_provider(self,previous,provider):
        self.provider = provider

    def save_and_exit(self):
        self.game.options["llm_provider"] = self.provider
        self.game.options["model_name"] = self.model_name
        self.game.options["openai_api_key"] = self.openai_api_key
        self.game.options["openrouter_api_key"] = self.openrouter_api_key
        self.game.options["ollama_base_url"] = self.ollama_base_url
        self.game.save_options()
        self.game.running = False
        
        

    def build_scene(self, game: object) -> List[SceneElement]:
        return [
            SimpleText("Options",48,(get_center_x(self.screen,get_default_font(48).size("Options")[0]),0)),
            Button(
                image=None,
                position=(get_center_x(self.screen, get_default_font(30).size("Save and Exit")[0]), self.screen.get_height() - 50),
                text=SimpleText("Save and Exit", 30, (0, 0), (0, 0, 0)),
                background_color=(255, 255, 255),
                hover_transform_strategy=ColorInverter(),
                click_function=self.save_and_exit
            ),
            self.rbg_gpt_model,
            self.rbg_open_source_models,
            self.txt_openai_key,
            self.txt_openrouter_key,
            self.rgb_provider
        ]
    
    def update(self):
        super().update()
        self.rbg_gpt_model.visible = self.rgb_provider.selected_value == "openai"
        self.rbg_open_source_models.visible = self.rgb_provider.selected_value != "openai"