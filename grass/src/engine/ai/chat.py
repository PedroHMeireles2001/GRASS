from __future__ import annotations

import queue
import threading
from http import HTTPStatus
from typing import TYPE_CHECKING

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.messages import AIMessage

from src.constants import DEBUG
from src.engine.ai.llm_provider import ProviderConfigurationError, ProviderName
from src.engine.registries import LLMProviderRegistry

if TYPE_CHECKING:
    from src.model.combat import Combat
    from typing import Any

    from langchain_classic.agents import AgentExecutor

    from src.engine.game_engine import Game


class TokenQueueHandler(BaseCallbackHandler):
    def __init__(self, chat: Chat) -> None:
        self.chat = chat
        self.has_text = False

    def on_llm_new_token(self, token: str, **kwargs: Any) -> None:
        if token:
            self.has_text = self.has_text or bool(token.strip())
            self.chat.token_queue.put(token)

    def on_tool_start(
        self, serialized: dict[str, Any], input_str: str, **kwargs: Any
    ) -> None:
        if DEBUG:
            tool_name = serialized.get("name")
            self.chat.token_queue.put(
                f"\n*[Sistema: Executando {tool_name}...]*\n"
            )


class Chat:
    def __init__(
        self, system_prompt: str, initial_message: str, game: Game
    ) -> None:
        self.history = [{"role": "model", "parts": [{"text": initial_message}]}]
        self.game = game
        self.system_prompt = system_prompt
        self.initial_message = initial_message
        self.token_queue: queue.Queue[str | Combat] = queue.Queue()
        self.agent_executor: AgentExecutor | None = None
        self.worker: threading.Thread | None = None

    def _build_executor(self) -> AgentExecutor:
        options = self.game.options
        provider = LLMProviderRegistry[
            options.get("llm_provider", ProviderName.OPENAI)
        ]
        llm = provider.provide(options)

        from langchain_classic.agents import (
            AgentExecutor,
            create_openai_tools_agent,
        )
        from langchain_classic.memory import ConversationBufferMemory
        from langchain_community.chat_message_histories import (
            ChatMessageHistory,
        )
        from langchain_core.messages import HumanMessage, SystemMessage
        from langchain_core.prompts import (
            ChatPromptTemplate,
            MessagesPlaceholder,
        )

        from src.engine.ai.tools import PlayerToolkit

        prompt = ChatPromptTemplate.from_messages(
            [
                SystemMessage(content=self.system_prompt),
                MessagesPlaceholder(variable_name="chat_history"),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )
        player_text = (
            self.game.player.to_text() if self.game.player else "Default"
        )
        initial_history = ChatMessageHistory(
            messages=[
                HumanMessage(f"Player\n{player_text}"),
                *[(HumanMessage if item["role"] == "user" else AIMessage)(
                    "".join(part["text"] for part in item["parts"])
                ) for item in self.history],
            ]
        )

        memory = ConversationBufferMemory(
            chat_memory=initial_history,
            memory_key="chat_history",
            return_messages=True,
        )

        tools = PlayerToolkit(self.game).get_tools()
        agent = create_openai_tools_agent(llm, tools, prompt)
        return AgentExecutor(
            agent=agent,
            tools=tools,
            memory=memory,
            verbose=False,
        )

    def is_generating(self) -> bool:
        return self.worker is not None and self.worker.is_alive()

    def submit(self, text: str) -> None:
        if self.is_generating():
            return

        self.worker = threading.Thread(
            target=self._run_agent, args=(text,), daemon=True
        )
        self.worker.start()

    def _run_agent(self, text: str) -> None:
        try:
            if self.agent_executor is None:
                self.agent_executor = self._build_executor()
            stream_handler = TokenQueueHandler(self)
            result = self.agent_executor.invoke(
                {"input": text}, config={"callbacks": [stream_handler]}
            )
            reply = AIMessage(content=result["output"]).text
            self.history.extend([{"role": "user", "parts": [{"text": text}]},
                                 {"role": "model", "parts": [{"text": reply}]}])
            if not stream_handler.has_text:
                self.token_queue.put(
                    reply
                    if reply.strip()
                    else "[O Mestre não retornou texto.]"
                )
        # Encaminha falhas dos provedores para a interface pela fila.
        except Exception as error:  # noqa: BLE001
            if getattr(error, "status_code", None) == HTTPStatus.UNAUTHORIZED:
                self.token_queue.put(
                    "[O provedor recusou a chave de API (HTTP 401). "
                    "Atualize a chave em Options.]"
                )
            elif isinstance(error, ProviderConfigurationError):
                self.token_queue.put(str(error))
            else:
                self.token_queue.put(f"[Erro ao consultar o Mestre: {type(error).__name__}]")
