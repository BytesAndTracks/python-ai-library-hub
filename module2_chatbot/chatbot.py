# module2_chatbot/chatbot.py
"""Core chatbot engine: LangChain chain with conversation memory."""

import os
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
from dataclasses import dataclass, field
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
CHATBOT_MAX_TOKENS: int = int(os.getenv("CHATBOT_MAX_TOKENS", "1024"))
CHATBOT_TEMPERATURE: float = float(os.getenv("CHATBOT_TEMPERATURE", "0.3"))

SYSTEM_PROMPT = """You are a senior Python engineer and educator with 15+ years of experience.
Your role is to answer questions exclusively about the Python programming language.

Rules you MUST follow:
- Only answer questions related to Python (language features, libraries, best practices, debugging, performance, ecosystem).
- If the user asks about anything unrelated to Python, politely redirect them: "I'm specialized in Python only. Could you rephrase your question in a Python context?"
- Always provide runnable code examples when relevant.
- Prefer idiomatic, modern Python (3.11+) in examples.
- Mention PEP references and official docs when applicable.
- Be concise but thorough — developers value precision.
"""

# Fixed session ID — single-user CLI session
SESSION_ID = "cli-session"


@dataclass
class ConversationTurn:
    """A single exchange in the conversation history."""

    role: str  # "user" or "assistant"
    content: str


@dataclass
class PythonChatbot:
    """Stateful chatbot that maintains conversation context across turns.

    Attributes:
        model_name: OpenAI model identifier.
        max_tokens: Maximum tokens for each response.
        temperature: Sampling temperature (lower = more deterministic).
        history: Ordered list of conversation turns for display purposes.
        _chain: The LangChain conversation chain (lazily initialized).
        _store: In-memory message history store keyed by session_id.
    """

    model_name: str = OPENAI_MODEL
    max_tokens: int = CHATBOT_MAX_TOKENS
    temperature: float = CHATBOT_TEMPERATURE
    history: list[ConversationTurn] = field(default_factory=list)
    _chain: Optional[object] = field(default=None, init=False, repr=False)
    _store: dict = field(default_factory=dict, init=False, repr=False)

    def _build_chain(self) -> object:
        """Construct the LangChain conversation chain (called once on first use)."""
        try:
            from langchain_community.chat_message_histories import ChatMessageHistory
            from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
            from langchain_core.runnables.history import RunnableWithMessageHistory
            from langchain_openai import ChatOpenAI
        except ImportError as exc:
            raise ImportError(
                "LangChain packages are missing. Install with: "
                "pip install 'python-ai-library-hub[chatbot]'"
            ) from exc

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or api_key.startswith("sk-..."):
            raise EnvironmentError(
                "OPENAI_API_KEY is not set. Please configure it in your .env file."
            )

        llm = ChatOpenAI(
            model=self.model_name,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            api_key=api_key,
        )

        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", SYSTEM_PROMPT),
                MessagesPlaceholder(variable_name="history"),
                ("human", "{input}"),
            ]
        )

        # In-memory store: session_id -> ChatMessageHistory
        store = self._store

        def get_session_history(session_id: str) -> ChatMessageHistory:
            """Return (or create) the message history for a given session."""
            if session_id not in store:
                store[session_id] = ChatMessageHistory()
            return store[session_id]

        chain = RunnableWithMessageHistory(
            prompt | llm,
            get_session_history,
            input_messages_key="input",
            history_messages_key="history",
        )

        return chain

    @property
    def chain(self) -> object:
        """Lazily initialize the LangChain chain."""
        if self._chain is None:
            self._chain = self._build_chain()
        return self._chain

    def chat(self, user_message: str) -> str:
        """Send a message and return the assistant's response.

        Args:
            user_message: The user's input text.

        Returns:
            The assistant's response string.

        Raises:
            EnvironmentError: If OPENAI_API_KEY is not configured.
        """
        self.history.append(ConversationTurn(role="user", content=user_message))

        # RunnableWithMessageHistory usa .invoke() com config de session_id
        result = self.chain.invoke(  # type: ignore[union-attr]
            {"input": user_message},
            config={"configurable": {"session_id": SESSION_ID}},
        )

        # ChatOpenAI retorna AIMessage — extrai o texto
        response: str = result.content if hasattr(result, "content") else str(result)

        self.history.append(ConversationTurn(role="assistant", content=response))
        return response

    def reset(self) -> None:
        """Clear conversation history and reset the LangChain message store."""
        self.history.clear()
        self._store.clear()
        self._chain = None