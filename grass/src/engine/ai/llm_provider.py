from __future__ import annotations

import os
from abc import ABC, abstractmethod
from enum import StrEnum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Any

    from langchain_core.language_models import BaseChatModel


class ProviderConfigurationError(ValueError):
    pass


class ProviderName(StrEnum):
    GEMINI = "gemini"
    OPENAI = "openai"
    OPENROUTER = "openrouter"
    OLLAMA = "ollama"


class LLMProvider(ABC):
    @abstractmethod
    def provide(self, options: dict[str, Any]) -> BaseChatModel:
        pass


class OpenAiProvider(LLMProvider):
    def provide(self, options: dict[str, Any]) -> BaseChatModel:
        api_key = (
            options.get("openai_api_key")
            or options.get("api_key")
            or os.getenv("OPENAI_API_KEY")
        )
        if not api_key or api_key == "SUA_CHAVE_OPENAI_AQUI":
            raise ProviderConfigurationError(
                "Configure an OpenAI API key to use the narrator."
            )

        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=options.get("model_name")
            or options.get("gpt_model", "gpt-3.5-turbo"),
            api_key=api_key,
            temperature=options.get("temperature", 1.2),
            streaming=True,
        )


class OllamaProvider(LLMProvider):
    def provide(self, options: dict[str, Any]) -> BaseChatModel:
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=options.get("model_name") or "llama3.1",
            temperature=options.get("temperature", 1.2),
            base_url=options.get("ollama_base_url") or "http://localhost:11434",
            streaming=True,
        )


class OpenRouterProvider(LLMProvider):
    def provide(self, options: dict[str, Any]) -> BaseChatModel:
        from langchain_openrouter import ChatOpenRouter

        return ChatOpenRouter(
            model=options.get("model_name") or "openai/gpt-4o-mini",
            temperature=options.get("temperature", 1.2),
            api_key=options.get("openrouter_api_key") or os.getenv("OPENROUTER_API_KEY"),
            streaming=True,
        )

class GeminiProvider(LLMProvider):
    def provide(self, options: dict[str, Any]) -> BaseChatModel:
        from langchain_openai import ChatOpenAI

        key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not key:
            raise ProviderConfigurationError("Configure GEMINI_API_KEY para usar o Gemini.")
        return ChatOpenAI(
            api_key=key,
            model=options.get("model_name") or "gemini-2.5-flash",
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        )
