from src.engine.ai.llm_provider import (
    GeminiProvider, OllamaProvider, OpenAiProvider, OpenRouterProvider, ProviderName,
)

LLMProviderRegistry = {
    ProviderName.OPENAI: OpenAiProvider(),
    ProviderName.OPENROUTER: OpenRouterProvider(),
    ProviderName.OLLAMA: OllamaProvider(),
    ProviderName.GEMINI: GeminiProvider(),
}
