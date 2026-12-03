from abc import ABC, abstractmethod

import os

class LLMProvider(ABC):
    @abstractmethod
    def provide(self, options):
        pass

class OpenAiProvider(LLMProvider):
    def provide(self, options):
        from langchain.chat_models import ChatOpenAI
        return ChatOpenAI(
            model=options.get("model_name", "gpt-3.5-turbo"),
            openai_api_key=options.get("openai_api_key", os.getenv("OPENAI_API_KEY", "")),
            temperature=options.get("temperature", 1.2),
            streaming=True,
        )

class OllamaProvider(LLMProvider):
    def provide(self, options):
        from langchain_ollama import ChatOllama
        return ChatOllama(
            model=options.get("model_name", "gpt-3.5-turbo"),
            temperature=options.get("temperature", 1.2),
            base_url=options.get("base_url", "http://localhost:11434"),
            streaming=True,
        )
    
class OpenRouterProvider(LLMProvider):
    def provide(self, options):
        from langchain_openrouter import ChatOpenRouter
        return ChatOpenRouter(
            model=options.get("model_name", "gpt-3.5-turbo"),
            temperature=options.get("temperature", 1.2),
            api_key=options.get("openrouter_api_key", os.getenv("OPENROUTER_API_KEY", "")),    
            streaming=True,
        )