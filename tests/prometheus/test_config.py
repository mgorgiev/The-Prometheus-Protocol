"""Tests for configuration system."""

import pytest
import tempfile
import os
from pathlib import Path

from prometheus.config import (
    PrometheusConfig,
    LLMConfig,
    PractitionerConfig,
    CouncilConfig,
    KnowledgeConfig,
    create_default_config,
    create_minimal_config,
    create_diverse_config,
    get_api_key,
)


class TestLLMConfig:
    """Tests for LLMConfig."""

    def test_create_config(self):
        """Test basic config creation."""
        config = LLMConfig(
            provider="anthropic",
            model="claude-sonnet-4-20250514",
        )
        assert config.provider == "anthropic"
        assert config.model == "claude-sonnet-4-20250514"
        assert config.temperature == 0.7  # default

    def test_custom_params(self):
        """Test custom parameters."""
        config = LLMConfig(
            provider="openai",
            model="gpt-4",
            temperature=0.5,
            max_tokens=2000,
        )
        assert config.temperature == 0.5
        assert config.max_tokens == 2000

    def test_to_dict(self):
        """Test serialization."""
        config = LLMConfig(
            provider="anthropic",
            model="test",
            temperature=0.8,
        )
        data = config.to_dict()
        assert data["provider"] == "anthropic"
        assert data["temperature"] == 0.8


class TestPractitionerConfig:
    """Tests for PractitionerConfig."""

    def test_defaults(self):
        """Test default configuration."""
        config = PractitionerConfig()
        assert config.max_steps == 50
        assert config.max_inventory == 10
        assert config.verbose is True
        assert config.llm is not None

    def test_custom_llm(self):
        """Test custom LLM configuration."""
        llm = LLMConfig(provider="openai", model="gpt-4")
        config = PractitionerConfig(llm=llm, max_steps=100)
        assert config.llm.provider == "openai"
        assert config.max_steps == 100


class TestCouncilConfig:
    """Tests for CouncilConfig."""

    def test_defaults(self):
        """Test default configuration."""
        config = CouncilConfig()
        assert config.max_cross_exam_rounds == 3
        assert config.enable_closing_arguments is True
        assert config.verbose is True

    def test_council_member_configs(self):
        """Test council member configurations exist."""
        config = CouncilConfig()
        assert config.scientist is not None
        assert config.safety_officer is not None
        assert config.archivist is not None
        assert config.statistician is not None
        assert config.historian is not None
        assert config.philosopher is not None


class TestKnowledgeConfig:
    """Tests for KnowledgeConfig."""

    def test_defaults(self):
        """Test default configuration."""
        config = KnowledgeConfig()
        assert config.manual_max_words == 500
        assert config.kb_max_recipes == 50
        assert config.memory_storage_path == "./prometheus_data"


class TestPrometheusConfig:
    """Tests for master PrometheusConfig."""

    def test_defaults(self):
        """Test default configuration."""
        config = PrometheusConfig()
        assert config.max_generations == 10
        assert config.auto_save is True
        assert config.detect_superstitions is True
        assert config.practitioner is not None
        assert config.council is not None
        assert config.knowledge is not None

    def test_to_dict(self):
        """Test serialization."""
        config = PrometheusConfig()
        data = config.to_dict()

        assert "practitioner" in data
        assert "council" in data
        assert "knowledge" in data
        assert "max_generations" in data

    def test_save_and_load_yaml(self):
        """Test YAML save/load roundtrip."""
        config = PrometheusConfig(
            max_generations=20,
            auto_save=False,
        )

        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            temp_path = f.name

        try:
            config.save_yaml(temp_path)
            loaded = PrometheusConfig.load_yaml(temp_path)

            assert loaded.max_generations == 20
            assert loaded.auto_save is False
        finally:
            os.unlink(temp_path)

    def test_from_dict(self):
        """Test creation from dictionary."""
        data = {
            "max_generations": 15,
            "auto_save": False,
            "practitioner": {
                "max_steps": 100,
                "verbose": False,
            },
            "council": {
                "max_cross_exam_rounds": 5,
            },
            "knowledge": {
                "manual_max_words": 300,
            },
        }

        config = PrometheusConfig.from_dict(data)
        assert config.max_generations == 15
        assert config.practitioner.max_steps == 100
        assert config.council.max_cross_exam_rounds == 5
        assert config.knowledge.manual_max_words == 300


class TestConfigFactories:
    """Tests for config factory functions."""

    def test_create_default_config(self):
        """Test default config factory."""
        config = create_default_config()
        assert isinstance(config, PrometheusConfig)

    def test_create_minimal_config(self):
        """Test minimal config factory."""
        config = create_minimal_config()
        assert isinstance(config, PrometheusConfig)

        # All should use same provider
        assert config.practitioner.llm.provider == "anthropic"
        assert config.council.scientist.llm.provider == "anthropic"
        assert config.council.safety_officer.llm.provider == "anthropic"

    def test_create_diverse_config(self):
        """Test diverse config factory."""
        config = create_diverse_config()
        assert isinstance(config, PrometheusConfig)

        # Should use different providers
        providers = {
            config.practitioner.llm.provider,
            config.council.scientist.llm.provider,
            config.council.safety_officer.llm.provider,
        }
        # Should have more than one unique provider
        assert len(providers) >= 2


class TestGetApiKey:
    """Tests for API key retrieval."""

    def test_get_anthropic_key(self):
        """Test getting Anthropic key."""
        # Set test key
        os.environ["ANTHROPIC_API_KEY"] = "test-key-123"
        key = get_api_key("anthropic")
        assert key == "test-key-123"
        del os.environ["ANTHROPIC_API_KEY"]

    def test_get_openai_key(self):
        """Test getting OpenAI key."""
        os.environ["OPENAI_API_KEY"] = "test-openai-key"
        key = get_api_key("openai")
        assert key == "test-openai-key"
        del os.environ["OPENAI_API_KEY"]

    def test_get_missing_key(self):
        """Test getting key for unknown provider."""
        key = get_api_key("unknown_provider")
        assert key is None

    def test_get_unset_key(self):
        """Test getting unset key."""
        # Ensure key is not set
        if "ANTHROPIC_API_KEY" in os.environ:
            del os.environ["ANTHROPIC_API_KEY"]

        key = get_api_key("anthropic")
        assert key is None
