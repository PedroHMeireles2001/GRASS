from __future__ import annotations

from http import HTTPStatus
from threading import Event
from typing import TYPE_CHECKING
from unittest.mock import Mock, patch

import httpx
from openai import AuthenticationError

from src.engine.ai.chat import Chat

if TYPE_CHECKING:
    from langchain_core.runnables import RunnableConfig


def test_placeholder_reports_configuration_error_on_submit() -> None:
    game = Mock(options={"openai_api_key": "SUA_CHAVE_OPENAI_AQUI"})
    chat = Chat("Narrate", "Welcome", game)
    assert chat.agent_executor is None
    chat.submit("Hello")
    assert "Configure an OpenAI API key" in chat.token_queue.get(timeout=5)


def test_slow_agent_setup_keeps_the_caller_free_and_ignores_resubmission() -> (
    None
):
    chat = Chat("Narrate", "Welcome", Mock())
    started = Event()
    resume = Event()
    executor = Mock()
    executor.invoke.return_value = {"output": "Welcome back"}

    def build_executor() -> Mock:
        started.set()
        assert resume.wait(timeout=5)
        return executor

    with patch.object(chat, "_build_executor", side_effect=build_executor):
        chat.submit("First")
        try:
            assert started.wait(timeout=5)
            assert chat.is_generating()
            chat.submit("Second")
        finally:
            resume.set()
            chat.worker.join(timeout=5)
    assert not chat.is_generating()
    executor.invoke.assert_called_once()
    assert executor.invoke.call_args.args == ({"input": "First"},)
    assert chat.token_queue.get_nowait() == "Welcome back"


def test_streamed_reply_is_only_queued_once() -> None:
    chat = Chat("Narrate", "Welcome", Mock())

    def invoke(
        inputs: dict[str, str], config: RunnableConfig
    ) -> dict[str, str]:
        handler = config["callbacks"][0]
        handler.on_llm_new_token("")
        handler.on_llm_new_token("Welcome")
        handler.on_llm_new_token(" back")
        return {"output": "Welcome back"}

    with patch.object(
        chat, "_build_executor", return_value=Mock(invoke=invoke)
    ):
        chat.submit("Hello")
        assert chat.worker is not None
        chat.worker.join(timeout=5)

    assert chat.token_queue.get_nowait() == "Welcome"
    assert chat.token_queue.get_nowait() == " back"
    assert chat.token_queue.empty()


def test_authentication_error_explains_how_to_replace_the_key() -> None:
    chat = Chat("Narrate", "Welcome", Mock())
    response = httpx.Response(
        HTTPStatus.UNAUTHORIZED,
        request=httpx.Request("POST", "https://example.invalid"),
    )
    error = AuthenticationError("private error", response=response, body=None)
    executor = Mock()
    executor.invoke.side_effect = error

    with patch.object(chat, "_build_executor", return_value=executor):
        chat.submit("Hello")
        message = chat.token_queue.get(timeout=5)

    assert "HTTP 401" in message
    assert "Options" in message
    assert "private error" not in message
