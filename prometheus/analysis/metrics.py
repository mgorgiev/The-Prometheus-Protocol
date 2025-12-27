"""Metrics collection and analysis for generational progress."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
import json


@dataclass
class GenerationMetrics:
    """Metrics for a single generation."""
    generation: int
    practitioner_model: str

    # Experiment metrics
    total_steps: int = 0
    total_reward: float = 0.0
    peak_reward: float = 0.0
    discoveries: int = 0
    deaths: int = 0
    successful_recipes: int = 0
    failed_recipes: int = 0

    # Knowledge metrics
    manual_word_count: int = 0
    recipes_documented: int = 0
    dangers_documented: int = 0
    hypotheses_formed: int = 0
    superstitions_detected: int = 0
    superstitions_corrected: int = 0

    # Council metrics
    debate_rounds: int = 0
    debate_duration_seconds: float = 0.0
    council_decisions: int = 0
    extended_council_activated: bool = False

    # Timing
    experiment_duration_seconds: float = 0.0
    total_duration_seconds: float = 0.0
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "generation": self.generation,
            "practitioner_model": self.practitioner_model,
            "experiment": {
                "total_steps": self.total_steps,
                "total_reward": self.total_reward,
                "peak_reward": self.peak_reward,
                "discoveries": self.discoveries,
                "deaths": self.deaths,
                "successful_recipes": self.successful_recipes,
                "failed_recipes": self.failed_recipes,
            },
            "knowledge": {
                "manual_word_count": self.manual_word_count,
                "recipes_documented": self.recipes_documented,
                "dangers_documented": self.dangers_documented,
                "hypotheses_formed": self.hypotheses_formed,
                "superstitions_detected": self.superstitions_detected,
                "superstitions_corrected": self.superstitions_corrected,
            },
            "council": {
                "debate_rounds": self.debate_rounds,
                "debate_duration_seconds": self.debate_duration_seconds,
                "council_decisions": self.council_decisions,
                "extended_council_activated": self.extended_council_activated,
            },
            "timing": {
                "experiment_duration_seconds": self.experiment_duration_seconds,
                "total_duration_seconds": self.total_duration_seconds,
                "timestamp": self.timestamp,
            },
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GenerationMetrics":
        metrics = cls(
            generation=data["generation"],
            practitioner_model=data["practitioner_model"],
        )
        exp = data.get("experiment", {})
        metrics.total_steps = exp.get("total_steps", 0)
        metrics.total_reward = exp.get("total_reward", 0.0)
        metrics.peak_reward = exp.get("peak_reward", 0.0)
        metrics.discoveries = exp.get("discoveries", 0)
        metrics.deaths = exp.get("deaths", 0)
        metrics.successful_recipes = exp.get("successful_recipes", 0)
        metrics.failed_recipes = exp.get("failed_recipes", 0)

        knowledge = data.get("knowledge", {})
        metrics.manual_word_count = knowledge.get("manual_word_count", 0)
        metrics.recipes_documented = knowledge.get("recipes_documented", 0)
        metrics.dangers_documented = knowledge.get("dangers_documented", 0)
        metrics.hypotheses_formed = knowledge.get("hypotheses_formed", 0)
        metrics.superstitions_detected = knowledge.get("superstitions_detected", 0)
        metrics.superstitions_corrected = knowledge.get("superstitions_corrected", 0)

        council = data.get("council", {})
        metrics.debate_rounds = council.get("debate_rounds", 0)
        metrics.debate_duration_seconds = council.get("debate_duration_seconds", 0.0)
        metrics.council_decisions = council.get("council_decisions", 0)
        metrics.extended_council_activated = council.get("extended_council_activated", False)

        timing = data.get("timing", {})
        metrics.experiment_duration_seconds = timing.get("experiment_duration_seconds", 0.0)
        metrics.total_duration_seconds = timing.get("total_duration_seconds", 0.0)
        metrics.timestamp = timing.get("timestamp", "")

        return metrics


class MetricsCollector:
    """Collects and analyzes metrics across generations."""

    def __init__(self):
        """Initialize metrics collector."""
        self.generation_metrics: List[GenerationMetrics] = []
        self.start_time: Optional[datetime] = None

    def start_generation(self, generation: int, practitioner_model: str) -> GenerationMetrics:
        """Start collecting metrics for a new generation.

        Args:
            generation: Generation number
            practitioner_model: Model used for practitioner

        Returns:
            The new GenerationMetrics object
        """
        self.start_time = datetime.now()
        metrics = GenerationMetrics(
            generation=generation,
            practitioner_model=practitioner_model,
        )
        self.generation_metrics.append(metrics)
        return metrics

    def get_current_metrics(self) -> Optional[GenerationMetrics]:
        """Get metrics for current generation."""
        if self.generation_metrics:
            return self.generation_metrics[-1]
        return None

    def record_experiment_end(
        self,
        total_steps: int,
        total_reward: float,
        discoveries: int,
        died: bool = False
    ):
        """Record experiment completion."""
        metrics = self.get_current_metrics()
        if metrics:
            metrics.total_steps = total_steps
            metrics.total_reward = total_reward
            metrics.discoveries = discoveries
            metrics.deaths = 1 if died else 0
            if self.start_time:
                metrics.experiment_duration_seconds = (
                    datetime.now() - self.start_time
                ).total_seconds()

    def record_recipe_attempt(self, success: bool, reward: float):
        """Record a recipe attempt."""
        metrics = self.get_current_metrics()
        if metrics:
            if success:
                metrics.successful_recipes += 1
            else:
                metrics.failed_recipes += 1
            if reward > metrics.peak_reward:
                metrics.peak_reward = reward

    def record_knowledge_state(
        self,
        manual_words: int,
        recipes: int,
        dangers: int,
        hypotheses: int
    ):
        """Record knowledge base state."""
        metrics = self.get_current_metrics()
        if metrics:
            metrics.manual_word_count = manual_words
            metrics.recipes_documented = recipes
            metrics.dangers_documented = dangers
            metrics.hypotheses_formed = hypotheses

    def record_superstition_analysis(self, detected: int, corrected: int):
        """Record superstition analysis results."""
        metrics = self.get_current_metrics()
        if metrics:
            metrics.superstitions_detected = detected
            metrics.superstitions_corrected = corrected

    def record_council_session(
        self,
        rounds: int,
        duration_seconds: float,
        decisions: int,
        extended_activated: bool
    ):
        """Record council session metrics."""
        metrics = self.get_current_metrics()
        if metrics:
            metrics.debate_rounds = rounds
            metrics.debate_duration_seconds = duration_seconds
            metrics.council_decisions = decisions
            metrics.extended_council_activated = extended_activated

    def finalize_generation(self):
        """Finalize metrics for current generation."""
        metrics = self.get_current_metrics()
        if metrics and self.start_time:
            metrics.total_duration_seconds = (
                datetime.now() - self.start_time
            ).total_seconds()
        self.start_time = None

    # Analysis methods

    def get_total_discoveries(self) -> int:
        """Get total discoveries across all generations."""
        return sum(m.discoveries for m in self.generation_metrics)

    def get_total_deaths(self) -> int:
        """Get total deaths across all generations."""
        return sum(m.deaths for m in self.generation_metrics)

    def get_average_reward(self) -> float:
        """Get average reward across all generations."""
        if not self.generation_metrics:
            return 0.0
        total = sum(m.total_reward for m in self.generation_metrics)
        return total / len(self.generation_metrics)

    def get_reward_trend(self) -> List[float]:
        """Get reward trend across generations."""
        return [m.total_reward for m in self.generation_metrics]

    def get_knowledge_growth(self) -> Dict[str, List[int]]:
        """Get knowledge growth across generations."""
        return {
            "manual_words": [m.manual_word_count for m in self.generation_metrics],
            "recipes": [m.recipes_documented for m in self.generation_metrics],
            "dangers": [m.dangers_documented for m in self.generation_metrics],
            "hypotheses": [m.hypotheses_formed for m in self.generation_metrics],
        }

    def get_superstition_trend(self) -> Dict[str, List[int]]:
        """Get superstition detection/correction trend."""
        return {
            "detected": [m.superstitions_detected for m in self.generation_metrics],
            "corrected": [m.superstitions_corrected for m in self.generation_metrics],
        }

    def get_efficiency_trend(self) -> List[float]:
        """Get reward per step efficiency trend."""
        efficiencies = []
        for m in self.generation_metrics:
            if m.total_steps > 0:
                efficiencies.append(m.total_reward / m.total_steps)
            else:
                efficiencies.append(0.0)
        return efficiencies

    def calculate_improvement_rate(self) -> float:
        """Calculate overall improvement rate across generations.

        Returns rate of reward increase per generation.
        """
        if len(self.generation_metrics) < 2:
            return 0.0

        rewards = [m.total_reward for m in self.generation_metrics]
        n = len(rewards)

        # Simple linear regression for trend
        x_mean = (n - 1) / 2
        y_mean = sum(rewards) / n

        numerator = sum((i - x_mean) * (r - y_mean) for i, r in enumerate(rewards))
        denominator = sum((i - x_mean) ** 2 for i in range(n))

        if denominator == 0:
            return 0.0

        return numerator / denominator

    def get_best_generation(self) -> Optional[GenerationMetrics]:
        """Get the generation with highest reward."""
        if not self.generation_metrics:
            return None
        return max(self.generation_metrics, key=lambda m: m.total_reward)

    def get_summary_stats(self) -> Dict[str, Any]:
        """Get summary statistics."""
        if not self.generation_metrics:
            return {"error": "No data collected"}

        return {
            "total_generations": len(self.generation_metrics),
            "total_discoveries": self.get_total_discoveries(),
            "total_deaths": self.get_total_deaths(),
            "average_reward": self.get_average_reward(),
            "improvement_rate": self.calculate_improvement_rate(),
            "best_generation": (
                self.get_best_generation().generation
                if self.get_best_generation() else None
            ),
            "best_reward": (
                self.get_best_generation().peak_reward
                if self.get_best_generation() else 0
            ),
            "total_superstitions_detected": sum(
                m.superstitions_detected for m in self.generation_metrics
            ),
            "total_superstitions_corrected": sum(
                m.superstitions_corrected for m in self.generation_metrics
            ),
        }

    def format_report(self) -> str:
        """Generate a formatted metrics report."""
        stats = self.get_summary_stats()

        if "error" in stats:
            return "No metrics collected yet."

        lines = [
            "=" * 60,
            "PROMETHEUS PROTOCOL - METRICS REPORT",
            "=" * 60,
            "",
            f"Total Generations: {stats['total_generations']}",
            f"Total Discoveries: {stats['total_discoveries']}",
            f"Total Deaths: {stats['total_deaths']}",
            "",
            "--- Performance ---",
            f"Average Reward: {stats['average_reward']:.2f}",
            f"Improvement Rate: {stats['improvement_rate']:.4f} per generation",
            f"Best Generation: {stats['best_generation']} (reward: {stats['best_reward']:.2f})",
            "",
            "--- Knowledge ---",
        ]

        knowledge = self.get_knowledge_growth()
        if knowledge["recipes"]:
            lines.append(f"Recipes Known: {knowledge['recipes'][-1]}")
            lines.append(f"Dangers Documented: {knowledge['dangers'][-1]}")
            lines.append(f"Hypotheses Formed: {knowledge['hypotheses'][-1]}")

        lines.extend([
            "",
            "--- Superstitions ---",
            f"Total Detected: {stats['total_superstitions_detected']}",
            f"Total Corrected: {stats['total_superstitions_corrected']}",
            "",
            "--- Generation Details ---",
        ])

        for m in self.generation_metrics[-5:]:  # Last 5 generations
            lines.append(
                f"Gen {m.generation}: reward={m.total_reward:.2f}, "
                f"steps={m.total_steps}, discoveries={m.discoveries}"
            )

        lines.append("=" * 60)
        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        """Export all metrics as dictionary."""
        return {
            "generations": [m.to_dict() for m in self.generation_metrics],
            "summary": self.get_summary_stats(),
        }

    def to_json(self, indent: int = 2) -> str:
        """Export metrics as JSON."""
        return json.dumps(self.to_dict(), indent=indent)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MetricsCollector":
        """Load metrics from dictionary."""
        collector = cls()
        for gen_data in data.get("generations", []):
            metrics = GenerationMetrics.from_dict(gen_data)
            collector.generation_metrics.append(metrics)
        return collector

    def save(self, filepath: str):
        """Save metrics to file."""
        with open(filepath, 'w') as f:
            f.write(self.to_json())

    @classmethod
    def load(cls, filepath: str) -> "MetricsCollector":
        """Load metrics from file."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return cls.from_dict(data)
