"""Factory for creating LLM providers."""

import os
from typing import Dict, List, Optional, Type
from .provider import LLMProvider
from .anthropic import AnthropicProvider
from .openai_provider import OpenAIProvider
from .gemini import GeminiProvider
from .cerebras import CerebrasProvider


# Environment variable names for API keys
API_KEY_ENV_VARS: Dict[str, str] = {
    "anthropic": "ANTHROPIC_API_KEY",
    "openai": "OPENAI_API_KEY",
    "gemini": "GOOGLE_API_KEY",
    "cerebras": "CEREBRAS_API_KEY",
}

# Registry of available providers
PROVIDERS: Dict[str, Type[LLMProvider]] = {
    "anthropic": AnthropicProvider,
    "claude": AnthropicProvider,  # Alias
    "openai": OpenAIProvider,
    "gpt": OpenAIProvider,  # Alias
    "gemini": GeminiProvider,
    "google": GeminiProvider,  # Alias
    "cerebras": CerebrasProvider,
}

# Default models for each provider
DEFAULT_MODELS: Dict[str, str] = {
    "anthropic": "claude-3-5-sonnet-20241022",
    "openai": "gpt-4o",
    "gemini": "gemini-1.5-pro",
    "cerebras": "llama3.1-70b",
}


def get_available_providers() -> List[str]:
    """Get list of available provider names."""
    return list(set(PROVIDERS.keys()) - {"claude", "gpt", "google"})  # Exclude aliases


def _get_canonical_name(provider_name: str) -> str:
    """Get canonical provider name from alias."""
    provider_name = provider_name.lower()
    if provider_name == "claude":
        return "anthropic"
    elif provider_name == "gpt":
        return "openai"
    elif provider_name == "google":
        return "gemini"
    return provider_name


def create_provider(
    provider_name: str,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    **kwargs
) -> LLMProvider:
    """Create an LLM provider instance.

    Args:
        provider_name: Name of the provider ('anthropic', 'openai', 'gemini', 'cerebras')
        api_key: API key for the provider (reads from environment if not provided)
        model: Optional model override (uses provider default if not specified)
        **kwargs: Additional provider-specific options

    Returns:
        Configured LLMProvider instance

    Raises:
        ValueError: If provider name is not recognized or API key not found
    """
    provider_name = provider_name.lower()

    if provider_name not in PROVIDERS:
        available = get_available_providers()
        raise ValueError(
            f"Unknown provider: '{provider_name}'. "
            f"Available providers: {available}"
        )

    # Get canonical name for lookups
    canonical_name = _get_canonical_name(provider_name)

    # Get API key from environment if not provided
    if api_key is None:
        env_var = API_KEY_ENV_VARS.get(canonical_name)
        if env_var:
            api_key = os.getenv(env_var)
        if not api_key:
            raise ValueError(
                f"No API key provided for '{provider_name}'. "
                f"Set {API_KEY_ENV_VARS.get(canonical_name, 'API_KEY')} environment variable "
                f"or pass api_key parameter."
            )

    provider_class = PROVIDERS[provider_name]

    # Use default model if not specified
    if model is None:
        model = DEFAULT_MODELS.get(canonical_name)

    return provider_class(api_key=api_key, model=model, **kwargs)


def create_provider_from_config(config: Dict) -> LLMProvider:
    """Create provider from a configuration dictionary.

    Args:
        config: Dictionary with keys:
            - provider: Provider name
            - api_key: (optional) API key - reads from environment if not provided
            - model: (optional) Model name
            - Additional provider-specific options

    Returns:
        Configured LLMProvider instance
    """
    config = dict(config)  # Copy to avoid mutation
    provider_name = config.pop("provider")
    api_key = config.pop("api_key", None)  # Optional - will read from env if not provided
    model = config.pop("model", None)

    return create_provider(
        provider_name=provider_name,
        api_key=api_key,
        model=model,
        **config
    )
