"""Anthropic Claude LLM provider."""

from typing import List, Optional
from .provider import LLMProvider, LLMResponse, Message, Role


class AnthropicProvider(LLMProvider):
    """Anthropic Claude API provider.

    Supported models:
    - claude-3-5-sonnet-20241022 (recommended)
    - claude-3-opus-20240229
    - claude-3-haiku-20240307
    """

    DEFAULT_MODEL = "claude-3-5-sonnet-20241022"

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
        return "anthropic"

    @property
    def client(self):
        """Lazy initialization of Anthropic client."""
        if self._client is None:
            try:
                import anthropic
                self._client = anthropic.Anthropic(api_key=self.api_key)
            except ImportError:
                raise ImportError(
                    "anthropic package not installed. "
                    "Install with: pip install anthropic"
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
        """Generate completion using Claude API."""
        # Separate system message from conversation
        system_content = ""
        conversation = []

        for msg in messages:
            if msg.role == Role.SYSTEM:
                system_content += msg.content + "\n"
            else:
                conversation.append({
                    "role": msg.role.value,
                    "content": msg.content
                })

        # Ensure conversation starts with user message
        if not conversation or conversation[0]["role"] != "user":
            conversation.insert(0, {"role": "user", "content": "Begin."})

        # Build request
        request_kwargs = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": conversation,
        }

        if system_content.strip():
            request_kwargs["system"] = system_content.strip()

        if stop_sequences:
            request_kwargs["stop_sequences"] = stop_sequences

        # Add any additional kwargs
        request_kwargs.update(kwargs)

        # Make API call
        response = self.client.messages.create(**request_kwargs)

        return LLMResponse(
            content=response.content[0].text,
            model=response.model,
            provider=self.name,
            usage={
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
            },
            finish_reason=response.stop_reason,
            raw_response=response,
        )
