"""Cerebras LLM provider."""

from typing import List, Optional
from .provider import LLMProvider, LLMResponse, Message, Role


class CerebrasProvider(LLMProvider):
    """Cerebras API provider.

    Cerebras provides fast inference for open-source models.

    Supported models:
    - llama3.1-70b (recommended)
    - llama3.1-8b
    """

    DEFAULT_MODEL = "llama3.1-70b"
    API_BASE = "https://api.cerebras.ai/v1"

    def __init__(
        self,
        api_key: str,
        model: str = DEFAULT_MODEL,
        **kwargs
    ):
        super().__init__(api_key, model, **kwargs)
        self._client = None

    @property
    def name(self) -> str:
        return "cerebras"

    @property
    def client(self):
        """Lazy initialization using OpenAI-compatible client."""
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(
                    api_key=self.api_key,
                    base_url=self.API_BASE,
                )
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
        """Generate completion using Cerebras API."""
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

        # Add any additional kwargs
        request_kwargs.update(kwargs)

        # Make API call
        response = self.client.chat.completions.create(**request_kwargs)

        choice = response.choices[0]

        # Extract usage
        usage = {}
        if response.usage:
            usage = {
                "input_tokens": response.usage.prompt_tokens,
                "output_tokens": response.usage.completion_tokens,
            }

        return LLMResponse(
            content=choice.message.content,
            model=response.model if hasattr(response, 'model') else self.model,
            provider=self.name,
            usage=usage,
            finish_reason=choice.finish_reason,
            raw_response=response,
        )
