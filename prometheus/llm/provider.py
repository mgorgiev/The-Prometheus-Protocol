"""Abstract base class for LLM providers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum


class Role(Enum):
    """Message roles for chat-style APIs."""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


@dataclass
class Message:
    """A single message in a conversation."""
    role: Role
    content: str

    def to_dict(self) -> Dict[str, str]:
        return {"role": self.role.value, "content": self.content}


@dataclass
class LLMResponse:
    """Response from an LLM provider."""
    content: str
    model: str
    provider: str
    usage: Dict[str, int] = field(default_factory=dict)
    finish_reason: Optional[str] = None
    raw_response: Optional[Any] = None

    @property
    def input_tokens(self) -> int:
        return self.usage.get("input_tokens", 0)

    @property
    def output_tokens(self) -> int:
        return self.usage.get("output_tokens", 0)


class LLMProvider(ABC):
    """Abstract base class for all LLM providers.

    Each provider must implement:
    - complete(): Generate a completion from messages
    - name: Provider identifier
    - model: Current model being used
    """

    def __init__(self, api_key: str, model: str, **kwargs):
        """Initialize the provider.

        Args:
            api_key: API key for the provider
            model: Model identifier to use
            **kwargs: Additional provider-specific options
        """
        self.api_key = api_key
        self._model = model
        self.options = kwargs

    @property
    @abstractmethod
    def name(self) -> str:
        """Provider name (e.g., 'anthropic', 'openai')."""
        pass

    @property
    def model(self) -> str:
        """Current model identifier."""
        return self._model

    @abstractmethod
    def complete(
        self,
        messages: List[Message],
        max_tokens: int = 1000,
        temperature: float = 0.7,
        stop_sequences: Optional[List[str]] = None,
        **kwargs
    ) -> LLMResponse:
        """Generate a completion from messages.

        Args:
            messages: List of messages in the conversation
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0-1)
            stop_sequences: Sequences that stop generation
            **kwargs: Additional provider-specific options

        Returns:
            LLMResponse with the generated content
        """
        pass

    def chat(
        self,
        system_prompt: str,
        user_message: str,
        max_tokens: int = 1000,
        temperature: float = 0.7,
        **kwargs
    ) -> str:
        """Convenience method for simple chat interactions.

        Args:
            system_prompt: System instructions
            user_message: User's message
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            **kwargs: Additional options

        Returns:
            The assistant's response content
        """
        messages = [
            Message(Role.SYSTEM, system_prompt),
            Message(Role.USER, user_message),
        ]
        response = self.complete(messages, max_tokens, temperature, **kwargs)
        return response.content

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(model={self.model})"
