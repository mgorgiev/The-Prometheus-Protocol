"""Pattern detection across generational data."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum, auto
from collections import Counter
import re


class PatternType(Enum):
    """Types of patterns that can be detected."""
    RECIPE_SUCCESS = auto()      # Consistent recipe success
    RECIPE_FAILURE = auto()      # Consistent recipe failure
    DANGER_PATTERN = auto()      # Recurring danger conditions
    SEQUENCE_PATTERN = auto()    # Successful action sequences
    HEAT_CORRELATION = auto()    # Heat level correlations
    INGREDIENT_AFFINITY = auto() # Ingredients that work well together
    LUCK_CORRELATION = auto()    # Potential luck-based correlation


@dataclass
class Pattern:
    """A detected pattern in the data."""
    pattern_type: PatternType
    description: str
    evidence: List[Dict[str, Any]]
    confidence: float  # 0.0 to 1.0
    occurrences: int
    first_seen_generation: int
    last_seen_generation: int
    is_valid: bool = True  # True patterns vs superstitions
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "pattern_type": self.pattern_type.name,
            "description": self.description,
            "evidence": self.evidence,
            "confidence": self.confidence,
            "occurrences": self.occurrences,
            "first_seen_generation": self.first_seen_generation,
            "last_seen_generation": self.last_seen_generation,
            "is_valid": self.is_valid,
            "metadata": self.metadata,
        }


class PatternDetector:
    """Detects patterns across generational experiment data.

    Analyzes life logs and memories to find:
    - Consistent recipe successes/failures
    - Dangerous conditions
    - Action sequences that lead to good outcomes
    - Correlations between variables
    """

    def __init__(self, min_occurrences: int = 2, confidence_threshold: float = 0.6):
        """Initialize pattern detector.

        Args:
            min_occurrences: Minimum times a pattern must occur
            confidence_threshold: Minimum confidence to report pattern
        """
        self.min_occurrences = min_occurrences
        self.confidence_threshold = confidence_threshold
        self.detected_patterns: List[Pattern] = []

    def analyze_memories(
        self,
        memories: List[Dict[str, Any]],
        current_generation: int
    ) -> List[Pattern]:
        """Analyze generational memories for patterns.

        Args:
            memories: List of generation memory dicts
            current_generation: Current generation number

        Returns:
            List of detected patterns
        """
        self.detected_patterns.clear()

        # Collect all experiment data
        all_experiments = self._extract_experiments(memories)

        # Run different pattern detectors
        self._detect_recipe_patterns(all_experiments, current_generation)
        self._detect_danger_patterns(all_experiments, current_generation)
        self._detect_sequence_patterns(all_experiments, current_generation)
        self._detect_heat_correlations(all_experiments, current_generation)
        self._detect_ingredient_affinities(all_experiments, current_generation)
        self._detect_luck_correlations(all_experiments, current_generation)

        # Filter by confidence threshold
        return [
            p for p in self.detected_patterns
            if p.confidence >= self.confidence_threshold
        ]

    def _extract_experiments(
        self,
        memories: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Extract experiment data from memories."""
        experiments = []
        for memory in memories:
            gen = memory.get("generation", 0)
            life_log = memory.get("life_log", {})

            # Extract steps from life log
            steps = life_log.get("steps", [])
            for step in steps:
                exp = {
                    "generation": gen,
                    "action": step.get("action", ""),
                    "observation": step.get("observation", ""),
                    "reward": step.get("reward", 0),
                    "inventory": step.get("state", {}).get("inventory", []),
                    "heat_level": step.get("state", {}).get("heat_level"),
                }
                experiments.append(exp)

        return experiments

    def _detect_recipe_patterns(
        self,
        experiments: List[Dict[str, Any]],
        current_gen: int
    ):
        """Detect consistent recipe outcomes."""
        # Group by action (recipe attempt)
        action_outcomes: Dict[str, List[Dict]] = {}

        for exp in experiments:
            action = exp["action"]
            if action.startswith("combine") or action.startswith("heat"):
                if action not in action_outcomes:
                    action_outcomes[action] = []
                action_outcomes[action].append({
                    "generation": exp["generation"],
                    "reward": exp["reward"],
                    "observation": exp["observation"],
                })

        # Find consistent patterns
        for action, outcomes in action_outcomes.items():
            if len(outcomes) < self.min_occurrences:
                continue

            rewards = [o["reward"] for o in outcomes]
            avg_reward = sum(rewards) / len(rewards)

            # Check for consistent success
            if avg_reward > 0.5:
                generations = [o["generation"] for o in outcomes]
                self.detected_patterns.append(Pattern(
                    pattern_type=PatternType.RECIPE_SUCCESS,
                    description=f"Action '{action}' consistently produces positive results",
                    evidence=outcomes[:5],  # Limit evidence
                    confidence=min(1.0, avg_reward),
                    occurrences=len(outcomes),
                    first_seen_generation=min(generations),
                    last_seen_generation=max(generations),
                    is_valid=True,
                    metadata={"action": action, "avg_reward": avg_reward},
                ))

            # Check for consistent failure
            elif avg_reward < -0.3:
                generations = [o["generation"] for o in outcomes]
                self.detected_patterns.append(Pattern(
                    pattern_type=PatternType.RECIPE_FAILURE,
                    description=f"Action '{action}' consistently fails",
                    evidence=outcomes[:5],
                    confidence=min(1.0, abs(avg_reward)),
                    occurrences=len(outcomes),
                    first_seen_generation=min(generations),
                    last_seen_generation=max(generations),
                    is_valid=True,
                    metadata={"action": action, "avg_reward": avg_reward},
                ))

    def _detect_danger_patterns(
        self,
        experiments: List[Dict[str, Any]],
        current_gen: int
    ):
        """Detect recurring danger conditions."""
        danger_keywords = ["explode", "toxic", "death", "danger", "fatal", "poison"]
        danger_conditions: Dict[str, List[Dict]] = {}

        for exp in experiments:
            obs = exp["observation"].lower()
            for keyword in danger_keywords:
                if keyword in obs:
                    # Extract context around danger
                    context = f"{exp['action']} -> {keyword}"
                    if context not in danger_conditions:
                        danger_conditions[context] = []
                    danger_conditions[context].append({
                        "generation": exp["generation"],
                        "action": exp["action"],
                        "observation": exp["observation"][:200],
                    })

        for context, occurrences in danger_conditions.items():
            if len(occurrences) >= self.min_occurrences:
                generations = [o["generation"] for o in occurrences]
                self.detected_patterns.append(Pattern(
                    pattern_type=PatternType.DANGER_PATTERN,
                    description=f"Danger detected: {context}",
                    evidence=occurrences[:3],
                    confidence=min(1.0, len(occurrences) / 5),
                    occurrences=len(occurrences),
                    first_seen_generation=min(generations),
                    last_seen_generation=max(generations),
                    is_valid=True,
                    metadata={"context": context},
                ))

    def _detect_sequence_patterns(
        self,
        experiments: List[Dict[str, Any]],
        current_gen: int
    ):
        """Detect action sequences that lead to good outcomes."""
        # Group by generation to get sequences
        gen_experiments: Dict[int, List[Dict]] = {}
        for exp in experiments:
            gen = exp["generation"]
            if gen not in gen_experiments:
                gen_experiments[gen] = []
            gen_experiments[gen].append(exp)

        # Look for 2-action sequences before high reward
        good_sequences: Dict[str, List[Dict]] = {}

        for gen, exps in gen_experiments.items():
            for i in range(2, len(exps)):
                if exps[i]["reward"] > 0.5:
                    # Found high reward, look at preceding actions
                    seq = f"{exps[i-2]['action']} -> {exps[i-1]['action']} -> {exps[i]['action']}"
                    if seq not in good_sequences:
                        good_sequences[seq] = []
                    good_sequences[seq].append({
                        "generation": gen,
                        "sequence": [exps[i-2]["action"], exps[i-1]["action"], exps[i]["action"]],
                        "final_reward": exps[i]["reward"],
                    })

        for seq, occurrences in good_sequences.items():
            if len(occurrences) >= self.min_occurrences:
                generations = [o["generation"] for o in occurrences]
                self.detected_patterns.append(Pattern(
                    pattern_type=PatternType.SEQUENCE_PATTERN,
                    description=f"Successful sequence: {seq}",
                    evidence=occurrences[:3],
                    confidence=min(1.0, len(occurrences) / 4),
                    occurrences=len(occurrences),
                    first_seen_generation=min(generations),
                    last_seen_generation=max(generations),
                    is_valid=True,
                    metadata={"sequence": seq},
                ))

    def _detect_heat_correlations(
        self,
        experiments: List[Dict[str, Any]],
        current_gen: int
    ):
        """Detect correlations between heat levels and outcomes."""
        heat_outcomes: Dict[str, List[float]] = {}

        for exp in experiments:
            heat = exp.get("heat_level")
            if heat:
                if heat not in heat_outcomes:
                    heat_outcomes[heat] = []
                heat_outcomes[heat].append(exp["reward"])

        for heat, rewards in heat_outcomes.items():
            if len(rewards) >= self.min_occurrences:
                avg_reward = sum(rewards) / len(rewards)
                if abs(avg_reward) > 0.3:  # Significant correlation
                    pattern_type = (
                        PatternType.HEAT_CORRELATION
                    )
                    direction = "positive" if avg_reward > 0 else "negative"
                    self.detected_patterns.append(Pattern(
                        pattern_type=pattern_type,
                        description=f"Heat level '{heat}' has {direction} correlation with outcomes",
                        evidence=[{"heat": heat, "avg_reward": avg_reward, "samples": len(rewards)}],
                        confidence=min(1.0, abs(avg_reward) + len(rewards) / 10),
                        occurrences=len(rewards),
                        first_seen_generation=1,
                        last_seen_generation=current_gen,
                        is_valid=True,
                        metadata={"heat_level": heat, "avg_reward": avg_reward},
                    ))

    def _detect_ingredient_affinities(
        self,
        experiments: List[Dict[str, Any]],
        current_gen: int
    ):
        """Detect ingredients that work well together."""
        # Extract ingredient pairs from combine actions
        pair_outcomes: Dict[Tuple[str, str], List[float]] = {}

        for exp in experiments:
            action = exp["action"]
            if action.startswith("combine"):
                # Parse ingredients from action
                match = re.search(r'combine\s+(\w+)\s+(\w+)', action)
                if match:
                    ing1, ing2 = sorted([match.group(1), match.group(2)])
                    pair = (ing1, ing2)
                    if pair not in pair_outcomes:
                        pair_outcomes[pair] = []
                    pair_outcomes[pair].append(exp["reward"])

        for pair, rewards in pair_outcomes.items():
            if len(rewards) >= self.min_occurrences:
                avg_reward = sum(rewards) / len(rewards)
                if avg_reward > 0.3:
                    self.detected_patterns.append(Pattern(
                        pattern_type=PatternType.INGREDIENT_AFFINITY,
                        description=f"Ingredients {pair[0]} and {pair[1]} combine well",
                        evidence=[{"pair": pair, "avg_reward": avg_reward, "trials": len(rewards)}],
                        confidence=min(1.0, avg_reward),
                        occurrences=len(rewards),
                        first_seen_generation=1,
                        last_seen_generation=current_gen,
                        is_valid=True,
                        metadata={"ingredients": pair, "avg_reward": avg_reward},
                    ))

    def _detect_luck_correlations(
        self,
        experiments: List[Dict[str, Any]],
        current_gen: int
    ):
        """Detect potential luck-based correlations (likely superstitions).

        These are patterns that exist due to the 10% luck factor,
        not due to actual mechanics.
        """
        # Look for inconsistent outcomes on same action
        action_variance: Dict[str, List[float]] = {}

        for exp in experiments:
            action = exp["action"]
            if action not in action_variance:
                action_variance[action] = []
            action_variance[action].append(exp["reward"])

        for action, rewards in action_variance.items():
            if len(rewards) >= 3:
                # Calculate variance
                avg = sum(rewards) / len(rewards)
                variance = sum((r - avg) ** 2 for r in rewards) / len(rewards)

                # High variance suggests luck involvement
                if variance > 0.2 and 0.05 < avg < 0.95:
                    # Some successes, some failures - might be luck
                    success_rate = len([r for r in rewards if r > 0]) / len(rewards)
                    if 0.05 < success_rate < 0.25:  # Around 10% success = luck
                        self.detected_patterns.append(Pattern(
                            pattern_type=PatternType.LUCK_CORRELATION,
                            description=f"Action '{action}' has variable outcomes (~{success_rate:.0%} success) - possible luck factor",
                            evidence=[{
                                "action": action,
                                "success_rate": success_rate,
                                "variance": variance,
                                "trials": len(rewards)
                            }],
                            confidence=0.5,  # Low confidence - might be superstition
                            occurrences=len(rewards),
                            first_seen_generation=1,
                            last_seen_generation=current_gen,
                            is_valid=False,  # Mark as potentially invalid
                            metadata={
                                "action": action,
                                "success_rate": success_rate,
                                "variance": variance,
                            },
                        ))

    def get_high_confidence_patterns(self, min_confidence: float = 0.8) -> List[Pattern]:
        """Get patterns with high confidence."""
        return [p for p in self.detected_patterns if p.confidence >= min_confidence]

    def get_patterns_by_type(self, pattern_type: PatternType) -> List[Pattern]:
        """Get patterns of a specific type."""
        return [p for p in self.detected_patterns if p.pattern_type == pattern_type]

    def summarize_patterns(self) -> str:
        """Get a text summary of detected patterns."""
        if not self.detected_patterns:
            return "No patterns detected yet."

        lines = [f"Detected {len(self.detected_patterns)} patterns:"]

        by_type: Dict[PatternType, List[Pattern]] = {}
        for p in self.detected_patterns:
            if p.pattern_type not in by_type:
                by_type[p.pattern_type] = []
            by_type[p.pattern_type].append(p)

        for ptype, patterns in by_type.items():
            lines.append(f"\n{ptype.name} ({len(patterns)}):")
            for p in patterns[:3]:  # Top 3 per type
                validity = "VALID" if p.is_valid else "UNCERTAIN"
                lines.append(f"  - [{validity}] {p.description} (conf: {p.confidence:.0%})")

        return "\n".join(lines)
