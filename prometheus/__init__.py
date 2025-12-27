"""
The Prometheus Protocol - Phase 2: Multi-Agent Knowledge Transfer System

This package implements a generational learning system where:
- Practitioners experiment in the Alchemy Lab using ReAct reasoning
- A Council of Elders debates and synthesizes knowledge
- Knowledge transfers across generations through tiered documentation

Components:
- agents/: Agent implementations (Practitioner, Council members)
- council/: Multi-turn debate orchestration
- llm/: Multi-provider LLM interface (Claude, OpenAI, Gemini, Cerebras)
- knowledge/: Tiered knowledge system (Manual, KB, Memory)
- analysis/: Pattern detection and superstition tracking
"""

__version__ = "0.1.0"

# Main entry points
from .orchestrator import PrometheusOrchestrator, run_prometheus
from .config import PrometheusConfig, create_default_config, create_diverse_config, create_minimal_config

# Knowledge system
from .knowledge.manual import CoreManual
from .knowledge.knowledge_base import KnowledgeBase
from .knowledge.memory import GenerationalMemory
from .knowledge.schemas import LifeLog, Recipe, Hypothesis

# Agents
from .agents.practitioner import PractitionerAgent
from .agents.council.scientist import ScientistAgent
from .agents.council.safety_officer import SafetyOfficerAgent
from .agents.council.archivist import ArchivistAgent

# Council
from .council.session import CouncilSession, CouncilResult

# Analysis
from .analysis.patterns import PatternDetector, Pattern
from .analysis.superstitions import SuperstitionDetector, Superstition
from .analysis.metrics import MetricsCollector, GenerationMetrics

__all__ = [
    # Main
    "PrometheusOrchestrator",
    "run_prometheus",
    "PrometheusConfig",
    "create_default_config",
    "create_diverse_config",
    "create_minimal_config",
    # Knowledge
    "CoreManual",
    "KnowledgeBase",
    "GenerationalMemory",
    "LifeLog",
    "Recipe",
    "Hypothesis",
    # Agents
    "PractitionerAgent",
    "ScientistAgent",
    "SafetyOfficerAgent",
    "ArchivistAgent",
    # Council
    "CouncilSession",
    "CouncilResult",
    # Analysis
    "PatternDetector",
    "Pattern",
    "SuperstitionDetector",
    "Superstition",
    "MetricsCollector",
    "GenerationMetrics",
]
