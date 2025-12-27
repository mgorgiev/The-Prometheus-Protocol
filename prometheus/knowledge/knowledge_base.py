"""Extended Knowledge Base - Structured JSON storage for detailed knowledge."""

import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

from .schemas import Recipe, Danger, Hypothesis


class KnowledgeBase:
    """Extended Knowledge Base for structured knowledge storage.

    This is Layer 2 of the tiered knowledge system. It stores:
    - Confirmed recipes with confidence scores
    - Known dangers and fatalities
    - Untested hypotheses
    - Strategic patterns

    Unlike the Core Manual (human-readable, 500 words), the KB is
    structured JSON that can grow unbounded.
    """

    DEFAULT_PATH = "data/knowledge/kb.json"

    def __init__(self, path: str = DEFAULT_PATH):
        """Initialize the knowledge base.

        Args:
            path: Path to the JSON file
        """
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

        self.version: int = 1
        self.last_updated: str = datetime.now().isoformat()

        self.recipes: Dict[str, Recipe] = {}
        self.dangers: Dict[str, Danger] = {}
        self.hypotheses: Dict[str, Hypothesis] = {}
        self.strategies: List[str] = []
        self.terminology: Dict[str, str] = {}  # Agreed-upon terms

        if self.path.exists():
            self.load()

    def load(self) -> None:
        """Load knowledge base from file."""
        with open(self.path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.version = data.get("version", 1)
        self.last_updated = data.get("last_updated", datetime.now().isoformat())

        # Load recipes
        self.recipes = {}
        for key, recipe_data in data.get("recipes", {}).items():
            self.recipes[key] = Recipe.from_dict(recipe_data)

        # Load dangers
        self.dangers = {}
        for key, danger_data in data.get("dangers", {}).items():
            self.dangers[key] = Danger.from_dict(danger_data)

        # Load hypotheses
        self.hypotheses = {}
        for key, hyp_data in data.get("hypotheses", {}).items():
            self.hypotheses[key] = Hypothesis.from_dict(hyp_data)

        self.strategies = data.get("strategies", [])
        self.terminology = data.get("terminology", {})

    def save(self) -> None:
        """Save knowledge base to file."""
        self.last_updated = datetime.now().isoformat()

        data = {
            "version": self.version,
            "last_updated": self.last_updated,
            "recipes": {k: v.to_dict() for k, v in self.recipes.items()},
            "dangers": {k: v.to_dict() for k, v in self.dangers.items()},
            "hypotheses": {k: v.to_dict() for k, v in self.hypotheses.items()},
            "strategies": self.strategies,
            "terminology": self.terminology,
        }

        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def add_recipe(self, recipe: Recipe) -> None:
        """Add or update a recipe."""
        key = recipe.key
        if key in self.recipes:
            # Update existing - increase test count
            existing = self.recipes[key]
            recipe.times_tested = existing.times_tested + 1
            recipe.times_succeeded = existing.times_succeeded + (1 if recipe.reward > 0 else 0)
            # Update confidence based on success rate
            if recipe.times_tested > 0:
                recipe.confidence = recipe.times_succeeded / recipe.times_tested
        self.recipes[key] = recipe
        self.save()

    def add_danger(self, danger: Danger) -> None:
        """Add or update a danger."""
        key = danger.key
        if key in self.dangers:
            existing = self.dangers[key]
            danger.death_count = existing.death_count + (1 if danger.fatal else 0)
            danger.confidence = min(1.0, existing.confidence + 0.1)
        self.dangers[key] = danger
        self.save()

    def add_hypothesis(self, hypothesis: Hypothesis) -> None:
        """Add a hypothesis for future testing."""
        key = hypothesis.key
        if key not in self.hypotheses:
            self.hypotheses[key] = hypothesis
            self.save()

    def mark_hypothesis_tested(
        self,
        key: str,
        result: str,
        was_successful: bool
    ) -> None:
        """Mark a hypothesis as tested."""
        if key in self.hypotheses:
            self.hypotheses[key].tested = True
            self.hypotheses[key].test_result = result
            self.save()

    def add_strategy(self, strategy: str) -> None:
        """Add a strategic insight."""
        if strategy not in self.strategies:
            self.strategies.append(strategy)
            self.save()

    def define_term(self, term: str, definition: str) -> None:
        """Define a term in the shared vocabulary."""
        self.terminology[term] = definition
        self.save()

    def get_recipe(self, key: str) -> Optional[Recipe]:
        """Get a recipe by key."""
        return self.recipes.get(key)

    def get_danger(self, key: str) -> Optional[Danger]:
        """Get a danger by key."""
        return self.dangers.get(key)

    def get_high_confidence_recipes(self, min_confidence: float = 0.8) -> List[Recipe]:
        """Get recipes with high confidence."""
        return [r for r in self.recipes.values() if r.confidence >= min_confidence]

    def get_fatal_dangers(self) -> List[Danger]:
        """Get all fatal dangers."""
        return [d for d in self.dangers.values() if d.fatal]

    def get_untested_hypotheses(self) -> List[Hypothesis]:
        """Get hypotheses that haven't been tested."""
        return [h for h in self.hypotheses.values() if not h.tested]

    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the knowledge base."""
        return {
            "version": self.version,
            "last_updated": self.last_updated,
            "recipe_count": len(self.recipes),
            "danger_count": len(self.dangers),
            "hypothesis_count": len(self.hypotheses),
            "untested_hypotheses": len(self.get_untested_hypotheses()),
            "strategy_count": len(self.strategies),
            "term_count": len(self.terminology),
        }

    def to_context_string(self) -> str:
        """Convert KB to a string suitable for LLM context."""
        lines = ["## Extended Knowledge Base\n"]

        if self.recipes:
            lines.append("### Confirmed Recipes")
            for recipe in sorted(self.recipes.values(), key=lambda r: -r.confidence):
                lines.append(
                    f"- {recipe.key}: {recipe.result} "
                    f"(reward: {recipe.reward}, confidence: {recipe.confidence:.0%})"
                )
            lines.append("")

        if self.dangers:
            lines.append("### Known Dangers")
            for danger in self.dangers.values():
                fatal_str = "FATAL" if danger.fatal else "harmful"
                lines.append(
                    f"- {danger.key}: {danger.result} ({fatal_str}, "
                    f"deaths: {danger.death_count})"
                )
            lines.append("")

        if self.hypotheses:
            untested = self.get_untested_hypotheses()
            if untested:
                lines.append("### Untested Hypotheses")
                for hyp in untested:
                    lines.append(
                        f"- {hyp.key}: expected {hyp.expected_outcome} "
                        f"({hyp.reasoning})"
                    )
                lines.append("")

        if self.strategies:
            lines.append("### Strategic Insights")
            for strategy in self.strategies:
                lines.append(f"- {strategy}")
            lines.append("")

        return "\n".join(lines)

    def summarize(self) -> str:
        """Get a human-readable summary of the knowledge base."""
        lines = []
        summary = self.get_summary()

        lines.append(f"Knowledge Base v{summary['version']}")
        lines.append(f"Last updated: {summary['last_updated']}")
        lines.append(f"Recipes: {summary['recipe_count']}")
        lines.append(f"Dangers: {summary['danger_count']}")
        lines.append(f"Hypotheses: {summary['hypothesis_count']} ({summary['untested_hypotheses']} untested)")
        lines.append(f"Strategies: {summary['strategy_count']}")
        lines.append(f"Terms defined: {summary['term_count']}")

        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        """Convert knowledge base to a dictionary."""
        return {
            "version": self.version,
            "last_updated": self.last_updated,
            "recipes": {k: v.to_dict() for k, v in self.recipes.items()},
            "dangers": {k: v.to_dict() for k, v in self.dangers.items()},
            "hypotheses": {k: v.to_dict() for k, v in self.hypotheses.items()},
            "strategies": self.strategies,
            "terminology": self.terminology,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any], path: str = DEFAULT_PATH) -> "KnowledgeBase":
        """Create a knowledge base from a dictionary."""
        kb = cls.__new__(cls)
        kb.path = Path(path)
        kb.version = data.get("version", 1)
        kb.last_updated = data.get("last_updated", datetime.now().isoformat())

        # Load recipes
        kb.recipes = {}
        for key, recipe_data in data.get("recipes", {}).items():
            kb.recipes[key] = Recipe.from_dict(recipe_data)

        # Load dangers
        kb.dangers = {}
        for key, danger_data in data.get("dangers", {}).items():
            kb.dangers[key] = Danger.from_dict(danger_data)

        # Load hypotheses
        kb.hypotheses = {}
        for key, hyp_data in data.get("hypotheses", {}).items():
            kb.hypotheses[key] = Hypothesis.from_dict(hyp_data)

        kb.strategies = data.get("strategies", [])
        kb.terminology = data.get("terminology", {})

        return kb
