"""OpenAI LLM provider."""

from typing import List, Optional
from .provider import LLMProvider, LLMResponse, Message, Role


class OpenAIProvider(LLMProvider):
    """OpenAI API provider.

    Supported models:
    - gpt-4o (recommended)
    - gpt-4-turbo
    - gpt-4
    - gpt-3.5-turbo
    - o1-preview
    - o1-mini
    """

    DEFAULT_MODEL = "gpt-4o"

    def __init__(
        self,
        api_key: str,
        model: str = DEFAULT_MODEL,
        organization: Optional[str] = None,
        **kwargs
    ):
        super().__init__(api_key, model, **kwargs)
        self.organization = organization
        self._client = None

    @property
    def name(self) -> str:
        return "openai"

    @property
    def client(self):
        """Lazy initialization of OpenAI client."""
        if self._client is None:
            try:
                from openai import OpenAI
                client_kwargs = {"api_key": self.api_key}
                if self.organization:
                    client_kwargs["organization"] = self.organization
                self._client = OpenAI(**client_kwargs)
            except ImportError:
                raise ImportError(
                    "openai package not installed. "
                    "Install with: pip install openai"
                )
        return self._client

    def complete(
        self,
        messages: List[Message],
        max_tokens: int = 1000,
        temperature: float = 0.7,
        stop_sequences: Optional[List[str]] = None,
        **kwargs
    ) -> LLMResponse:
        """Generate completion using OpenAI API."""
        # Convert messages to OpenAI format
        openai_messages = [msg.to_dict() for msg in messages]

        # Build request
        request_kwargs = {
            "model": self.model,
            "messages": openai_messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        if stop_sequences:
            request_kwargs["stop"] = stop_sequences

        # Handle o1 models (no system prompt, no temperature)
        if self.model.startswith("o1"):
            request_kwargs.pop("temperature", None)
            # Convert system messages to user messages for o1
            for msg in openai_messages:
                if msg["role"] == "system":
                    msg["role"] = "user"
                    msg["content"] = f"[System Instructions]\n{msg['content']}"

        # Add any additional kwargs
        request_kwargs.update(kwargs)

        # Make API call
        response = self.client.chat.completions.create(**request_kwargs)

        choice = response.choices[0]

        return LLMResponse(
            content=choice.message.content,
            model=response.model,
            provider=self.name,
            usage={
                "input_tokens": response.usage.prompt_tokens,
                "output_tokens": response.usage.completion_tokens,
            },
            finish_reason=choice.finish_reason,
            raw_response=response,
        )
