"""Configuration management for The Prometheus Protocol."""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from pathlib import Path
import os
import yaml


@dataclass
class LLMConfig:
    """Configuration for an LLM provider."""
    provider: str  # "anthropic", "openai", "gemini", "cerebras"
    model: str
    api_key: Optional[str] = None  # If None, reads from env
    temperature: float = 0.7
    max_tokens: int = 1000

    def to_dict(self) -> Dict[str, Any]:
        return {
            "provider": self.provider,
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }


@dataclass
class PractitionerConfig:
    """Configuration for the Practitioner agent."""
    llm: LLMConfig = field(default_factory=lambda: LLMConfig(
        provider="anthropic",
        model="claude-sonnet-4-20250514",
        temperature=0.8,
        max_tokens=1500,
    ))
    max_steps: int = 50
    max_inventory: int = 10
    verbose: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "llm": self.llm.to_dict(),
            "max_steps": self.max_steps,
            "max_inventory": self.max_inventory,
            "verbose": self.verbose,
        }


@dataclass
class CouncilMemberConfig:
    """Configuration for a council member."""
    enabled: bool = True
    llm: Optional[LLMConfig] = None  # If None, uses default
    min_generation: int = 1  # Minimum generation to activate


@dataclass
class CouncilConfig:
    """Configuration for the Council of Elders."""
    # Core council (always active)
    scientist: CouncilMemberConfig = field(default_factory=lambda: CouncilMemberConfig(
        llm=LLMConfig(provider="anthropic", model="claude-sonnet-4-20250514")
    ))
    safety_officer: CouncilMemberConfig = field(default_factory=lambda: CouncilMemberConfig(
        llm=LLMConfig(provider="openai", model="gpt-4")
    ))
    archivist: CouncilMemberConfig = field(default_factory=lambda: CouncilMemberConfig(
        llm=LLMConfig(provider="anthropic", model="claude-sonnet-4-20250514")
    ))

    # Extended council
    statistician: CouncilMemberConfig = field(default_factory=lambda: CouncilMemberConfig(
        llm=LLMConfig(provider="gemini", model="gemini-pro"),
        min_generation=3,
    ))
    historian: CouncilMemberConfig = field(default_factory=lambda: CouncilMemberConfig(
        llm=LLMConfig(provider="openai", model="gpt-4"),
        min_generation=5,
    ))
    philosopher: CouncilMemberConfig = field(default_factory=lambda: CouncilMemberConfig(
        llm=LLMConfig(provider="anthropic", model="claude-sonnet-4-20250514"),
        min_generation=1,  # Activated on conflict
    ))

    # Debate settings
    max_cross_exam_rounds: int = 3
    enable_closing_arguments: bool = True
    archivist_clarifying_questions: int = 2
    philosopher_on_conflict: bool = True

    verbose: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "max_cross_exam_rounds": self.max_cross_exam_rounds,
            "enable_closing_arguments": self.enable_closing_arguments,
            "archivist_clarifying_questions": self.archivist_clarifying_questions,
            "philosopher_on_conflict": self.philosopher_on_conflict,
            "verbose": self.verbose,
        }


@dataclass
class KnowledgeConfig:
    """Configuration for the knowledge system."""
    manual_max_words: int = 500
    kb_max_recipes: int = 50
    kb_max_dangers: int = 20
    kb_max_hypotheses: int = 30
    memory_storage_path: str = "./prometheus_data"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "manual_max_words": self.manual_max_words,
            "kb_max_recipes": self.kb_max_recipes,
            "kb_max_dangers": self.kb_max_dangers,
            "kb_max_hypotheses": self.kb_max_hypotheses,
            "memory_storage_path": self.memory_storage_path,
        }


@dataclass
class PrometheusConfig:
    """Master configuration for The Prometheus Protocol."""
    # Component configs
    practitioner: PractitionerConfig = field(default_factory=PractitionerConfig)
    council: CouncilConfig = field(default_factory=CouncilConfig)
    knowledge: KnowledgeConfig = field(default_factory=KnowledgeConfig)

    # Experiment settings
    max_generations: int = 10
    auto_save: bool = True
    save_interval: int = 1  # Save every N generations

    # Analysis settings
    detect_superstitions: bool = True
    pattern_min_occurrences: int = 2
    pattern_confidence_threshold: float = 0.6

    # Environment settings
    environment_seed: Optional[int] = None  # For reproducibility

    def to_dict(self) -> Dict[str, Any]:
        return {
            "practitioner": self.practitioner.to_dict(),
            "council": self.council.to_dict(),
            "knowledge": self.knowledge.to_dict(),
            "max_generations": self.max_generations,
            "auto_save": self.auto_save,
            "save_interval": self.save_interval,
            "detect_superstitions": self.detect_superstitions,
            "pattern_min_occurrences": self.pattern_min_occurrences,
            "pattern_confidence_threshold": self.pattern_confidence_threshold,
            "environment_seed": self.environment_seed,
        }

    def save_yaml(self, path: str):
        """Save configuration to YAML file."""
        with open(path, 'w') as f:
            yaml.dump(self.to_dict(), f, default_flow_style=False)

    @classmethod
    def load_yaml(cls, path: str) -> "PrometheusConfig":
        """Load configuration from YAML file."""
        with open(path, 'r') as f:
            data = yaml.safe_load(f)
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PrometheusConfig":
        """Create config from dictionary."""
        config = cls()

        # Load practitioner config
        if "practitioner" in data:
            p = data["practitioner"]
            if "llm" in p:
                config.practitioner.llm = LLMConfig(**p["llm"])
            config.practitioner.max_steps = p.get("max_steps", 50)
            config.practitioner.max_inventory = p.get("max_inventory", 10)
            config.practitioner.verbose = p.get("verbose", True)

        # Load council config
        if "council" in data:
            c = data["council"]
            config.council.max_cross_exam_rounds = c.get("max_cross_exam_rounds", 3)
            config.council.enable_closing_arguments = c.get("enable_closing_arguments", True)
            config.council.archivist_clarifying_questions = c.get("archivist_clarifying_questions", 2)
            config.council.philosopher_on_conflict = c.get("philosopher_on_conflict", True)
            config.council.verbose = c.get("verbose", True)

        # Load knowledge config
        if "knowledge" in data:
            k = data["knowledge"]
            config.knowledge.manual_max_words = k.get("manual_max_words", 500)
            config.knowledge.kb_max_recipes = k.get("kb_max_recipes", 50)
            config.knowledge.kb_max_dangers = k.get("kb_max_dangers", 20)
            config.knowledge.kb_max_hypotheses = k.get("kb_max_hypotheses", 30)
            config.knowledge.memory_storage_path = k.get("memory_storage_path", "./prometheus_data")

        # Load experiment settings
        config.max_generations = data.get("max_generations", 10)
        config.auto_save = data.get("auto_save", True)
        config.save_interval = data.get("save_interval", 1)

        # Load analysis settings
        config.detect_superstitions = data.get("detect_superstitions", True)
        config.pattern_min_occurrences = data.get("pattern_min_occurrences", 2)
        config.pattern_confidence_threshold = data.get("pattern_confidence_threshold", 0.6)

        config.environment_seed = data.get("environment_seed")

        return config


def get_api_key(provider: str) -> Optional[str]:
    """Get API key for a provider from environment."""
    key_mapping = {
        "anthropic": "ANTHROPIC_API_KEY",
        "openai": "OPENAI_API_KEY",
        "gemini": "GOOGLE_API_KEY",
        "cerebras": "CEREBRAS_API_KEY",
    }
    env_var = key_mapping.get(provider)
    if env_var:
        return os.environ.get(env_var)
    return None


def create_default_config() -> PrometheusConfig:
    """Create a default configuration."""
    return PrometheusConfig()


def create_minimal_config() -> PrometheusConfig:
    """Create a minimal configuration using only one provider."""
    config = PrometheusConfig()

    # Use Claude for everything
    claude_config = LLMConfig(
        provider="anthropic",
        model="claude-sonnet-4-20250514",
    )

    config.practitioner.llm = claude_config
    config.council.scientist.llm = claude_config
    config.council.safety_officer.llm = claude_config
    config.council.archivist.llm = claude_config
    config.council.statistician.llm = claude_config
    config.council.historian.llm = claude_config
    config.council.philosopher.llm = claude_config

    return config


def create_diverse_config() -> PrometheusConfig:
    """Create a configuration using multiple providers."""
    config = PrometheusConfig()

    # Practitioner: Claude for exploration
    config.practitioner.llm = LLMConfig(
        provider="anthropic",
        model="claude-sonnet-4-20250514",
        temperature=0.8,
    )

    # Scientist: Gemini for discovery
    config.council.scientist.llm = LLMConfig(
        provider="gemini",
        model="gemini-1.5-pro",
        temperature=0.7,
    )

    # Safety Officer: GPT-4 for caution
    config.council.safety_officer.llm = LLMConfig(
        provider="openai",
        model="gpt-4",
        temperature=0.3,
    )

    # Archivist: Claude for synthesis
    config.council.archivist.llm = LLMConfig(
        provider="anthropic",
        model="claude-sonnet-4-20250514",
        temperature=0.5,
    )

    # Statistician: Cerebras for speed
    config.council.statistician.llm = LLMConfig(
        provider="cerebras",
        model="llama3.1-70b",
        temperature=0.4,
    )

    # Historian: GPT-4 for memory
    config.council.historian.llm = LLMConfig(
        provider="openai",
        model="gpt-4",
        temperature=0.5,
    )

    # Philosopher: Claude for reasoning
    config.council.philosopher.llm = LLMConfig(
        provider="anthropic",
        model="claude-sonnet-4-20250514",
        temperature=0.6,
    )

    return config
