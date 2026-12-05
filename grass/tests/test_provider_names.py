import json

import pytest

from src.engine.ai.llm_provider import ProviderName


@pytest.mark.parametrize("saved_name", ["openai", "openrouter", "ollama"])
def test_provider_name_round_trips_through_options(saved_name: str) -> None:
    provider = ProviderName(saved_name)
    options = json.loads(json.dumps({"llm_provider": provider}))
    assert options["llm_provider"] == saved_name
