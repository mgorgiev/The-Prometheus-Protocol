"""Google Gemini LLM provider."""

from typing import List, Optional
from .provider import LLMProvider, LLMResponse, Message, Role


class GeminiProvider(LLMProvider):
    """Google Gemini API provider.

    Supported models:
    - gemini-1.5-pro (recommended)
    - gemini-1.5-flash
    - gemini-pro
    """

    DEFAULT_MODEL = "gemini-1.5-pro"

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
        return "gemini"

    @property
    def client(self):
        """Lazy initialization of Gemini client."""
        if self._client is None:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self._client = genai
            except ImportError:
                raise ImportError(
                    "google-generativeai package not installed. "
                    "Install with: pip install google-generativeai"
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
        """Generate completion using Gemini API."""
        # Separate system instruction from conversation
        system_instruction = ""
        conversation_parts = []

        for msg in messages:
            if msg.role == Role.SYSTEM:
                system_instruction += msg.content + "\n"
            elif msg.role == Role.USER:
                conversation_parts.append({"role": "user", "parts": [msg.content]})
            elif msg.role == Role.ASSISTANT:
                conversation_parts.append({"role": "model", "parts": [msg.content]})

        # Configure generation
        generation_config = {
            "max_output_tokens": max_tokens,
            "temperature": temperature,
        }

        if stop_sequences:
            generation_config["stop_sequences"] = stop_sequences

        # Create model with system instruction
        model_kwargs = {}
        if system_instruction.strip():
            model_kwargs["system_instruction"] = system_instruction.strip()

        model = self.client.GenerativeModel(
            model_name=self.model,
            generation_config=generation_config,
            **model_kwargs
        )

        # Start chat and get response
        if conversation_parts:
            chat = model.start_chat(history=conversation_parts[:-1])
            last_message = conversation_parts[-1]["parts"][0] if conversation_parts else "Begin."
            response = chat.send_message(last_message)
        else:
            response = model.generate_content("Begin.")

        # Extract usage if available
        usage = {}
        if hasattr(response, "usage_metadata"):
            usage = {
                "input_tokens": getattr(response.usage_metadata, "prompt_token_count", 0),
                "output_tokens": getattr(response.usage_metadata, "candidates_token_count", 0),
            }

        return LLMResponse(
            content=response.text,
            model=self.model,
            provider=self.name,
            usage=usage,
            finish_reason=getattr(response.candidates[0], "finish_reason", None) if response.candidates else None,
            raw_response=response,
        )
