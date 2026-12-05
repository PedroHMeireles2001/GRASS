from __future__ import annotations

from collections.abc import Callable
import threading
import queue
from typing import TYPE_CHECKING

from langchain_core.messages import AIMessage

from src.engine.ai.llm_provider import ProviderName
from src.engine.Registry import LLMProviderRegistry

if TYPE_CHECKING:
    from typing import Any

    from langchain_classic.agents import AgentExecutor

    from src.engine.Game import Game


class Chat:
    def __init__(
        self, system_prompt: str, initial_message: str, game: Game
    ) -> None:
        self.history = [{"role": "model", "parts": [{"text": initial_message}]}]
        self.token_queue = queue.Queue()
        self.game = game
        self.system_prompt = system_prompt
        self.initial_message = initial_message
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
                *[
                    (HumanMessage if item["role"] == "user" else AIMessage)(item["parts"][0]["text"])
                    for item in self.history
                ],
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

    def send_message(self, text: str, callback: Callable[[str], None]) -> None:
        if self.is_generating():
            return
        self.worker = threading.Thread(target=self._reply, args=(text, callback), daemon=True)
        self.worker.start()

    def _reply(self, text: str, callback: Callable[[str], None]) -> None:
        try:
            if self.agent_executor is None:
                self.agent_executor = self._build_executor()
            result = self.agent_executor.invoke({"input": text})
            reply = AIMessage(content=result["output"]).text or "[O Mestre não retornou texto.]"
            self.history.extend([
                {"role": "user", "parts": [{"text": text}]},
                {"role": "model", "parts": [{"text": reply}]},
            ])
        except Exception as error:
            reply = f"[Erro ao consultar o Mestre: {type(error).__name__}]"
        callback(reply)
