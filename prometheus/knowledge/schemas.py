"""Data schemas for the knowledge system using Pydantic."""

from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict
from enum import Enum
import json


class Outcome(Enum):
    """Possible experiment outcomes."""
    SUCCESS = "success"
    DEATH = "death"
    TIMEOUT = "timeout"
    ONGOING = "ongoing"


@dataclass
class Recipe:
    """A discovered or hypothesized recipe."""
    ingredients: List[str]
    heat_level: Optional[str]  # "OFF", "LOW", "HIGH", or None for "any"
    result: str
    reward: float
    confidence: float  # 0.0 to 1.0
    times_tested: int = 0
    times_succeeded: int = 0
    discovered_generation: int = 0
    notes: str = ""

    @property
    def key(self) -> str:
        """Unique key for this recipe."""
        ingredients_str = "+".join(sorted(self.ingredients))
        heat_str = self.heat_level if self.heat_level else "ANY"
        return f"{ingredients_str}@{heat_str}"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Recipe":
        return cls(**data)


@dataclass
class Danger:
    """A known danger or fatal combination."""
    ingredients: List[str]
    heat_level: Optional[str]
    result: str
    reward: float
    fatal: bool
    confidence: float
    discovered_generation: int = 0
    death_count: int = 0
    notes: str = ""

    @property
    def key(self) -> str:
        ingredients_str = "+".join(sorted(self.ingredients))
        heat_str = self.heat_level if self.heat_level else "ANY"
        return f"{ingredients_str}@{heat_str}"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Danger":
        return cls(**data)


@dataclass
class Hypothesis:
    """An untested hypothesis about a recipe."""
    ingredients: List[str]
    heat_level: Optional[str]
    expected_outcome: str  # "positive", "negative", "unknown"
    reasoning: str
    proposed_generation: int
    tested: bool = False
    test_result: Optional[str] = None

    @property
    def key(self) -> str:
        ingredients_str = "+".join(sorted(self.ingredients))
        heat_str = self.heat_level if self.heat_level else "ANY"
        return f"{ingredients_str}@{heat_str}"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Hypothesis":
        return cls(**data)


@dataclass
class LifeLogStep:
    """A single step in the Practitioner's journey."""
    step_number: int
    observation: str
    thought: str
    plan: str
    decision: str
    action: str
    result_observation: str
    reward: float
    cumulative_reward: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LifeLogStep":
        return cls(**data)


@dataclass
class LifeLog:
    """Complete log of a Practitioner's experiment."""
    generation: int
    practitioner_model: str
    practitioner_provider: str
    start_time: str
    end_time: Optional[str] = None
    total_steps: int = 0
    total_reward: float = 0.0
    outcome: str = "ongoing"  # "success", "death", "timeout", "ongoing"
    death_cause: Optional[str] = None
    final_thoughts: Optional[str] = None
    steps: List[LifeLogStep] = field(default_factory=list)
    discoveries: List[str] = field(default_factory=list)
    hypotheses_tested: List[str] = field(default_factory=list)

    @property
    def practitioner_died(self) -> bool:
        """Check if the practitioner died during the experiment."""
        return self.outcome == "death"

    def add_step(self, step: LifeLogStep):
        """Add a step to the log."""
        self.steps.append(step)
        self.total_steps = len(self.steps)
        self.total_reward = step.cumulative_reward

    def finalize(
        self,
        outcome: str,
        final_thoughts: Optional[str] = None,
        death_cause: Optional[str] = None
    ):
        """Finalize the log when experiment ends."""
        self.end_time = datetime.now().isoformat()
        self.outcome = outcome
        self.final_thoughts = final_thoughts
        self.death_cause = death_cause

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["steps"] = [s.to_dict() if hasattr(s, 'to_dict') else s for s in self.steps]
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LifeLog":
        steps_data = data.pop("steps", [])
        log = cls(**data)
        log.steps = [
            LifeLogStep.from_dict(s) if isinstance(s, dict) else s
            for s in steps_data
        ]
        return log

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    @classmethod
    def from_json(cls, json_str: str) -> "LifeLog":
        return cls.from_dict(json.loads(json_str))


@dataclass
class DebateStatement:
    """A statement made during council debate."""
    speaker: str
    phase: str  # "opening", "cross_exam", "closing", "clarification"
    round_number: int
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CouncilDecision:
    """A decision made by the council."""
    topic: str
    decision: str
    reasoning: str
    votes: Dict[str, bool]
    confidence: float
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class GenerationMeta:
    """Metadata for a complete generation."""
    generation_id: int
    timestamp: str
    practitioner_config: Dict[str, str]
    council_config: Dict[str, str]
    life_log_path: str
    debate_transcript_path: str
    manual_version_input: int
    manual_version_output: int
    outcome: str
    total_reward: float
    discoveries: List[str]
    deaths: List[str]
    key_decisions: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GenerationMeta":
        return cls(**data)
