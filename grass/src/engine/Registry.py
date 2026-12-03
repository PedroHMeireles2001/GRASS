
from src.model.entity import Entity
from src.engine.ai.llm_provider import LLMProvider, OllamaProvider, OpenAiProvider, OpenRouterProvider

class BaseRegistry[T]:
    def __init__(self):
        self._items: dict[str, T] = {}

    def register(self, item_id: str, item: T) -> None:
        self._items[item_id] = item

    def get(self, item_id: str) -> T | None:
        return self._items.get(item_id)
    

SkillRegistry.register("accurate_attack", EffectSkill(
    name="Accurate Attack",
    min_level=1,
    cost=10,
    classes=[CharacterClassEnum.WARRIOR, CharacterClassEnum.RANGER],
    description="A precise attack that ignores enemy armor.",
    enum=SkillEnum.ACCURATE_ATTACK,
    effect=EffectEnum.ARMOR_PIERCING,
    duration=0,
    is_combat=True,
    is_targeted=True,
    skip_turn=True,
    passive=False
))

EnemyRegistry = BaseRegistry[Entity]()

# Registrando os LLM Providers
LLMProviderRegistry = BaseRegistry[LLMProvider]()
LLMProviderRegistry.register("openai", OpenAiProvider())
LLMProviderRegistry.register("openrouter", OpenRouterProvider())
LLMProviderRegistry.register("ollama", OllamaProvider())
