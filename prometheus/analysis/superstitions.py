"""Superstition detection - identifying false beliefs."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum, auto


class SuperstitionType(Enum):
    """Types of superstitions."""
    LUCK_BASED = auto()          # Belief based on 10% luck factor
    COINCIDENTAL = auto()        # Correlation without causation
    OVERGENERALIZED = auto()     # Too broad conclusion from limited data
    SINGLE_INSTANCE = auto()     # Belief from one experience
    CONFIRMATION_BIAS = auto()   # Selective memory of confirming evidence
    RITUAL = auto()              # Unnecessary ritual believed to help


@dataclass
class Superstition:
    """A detected false belief."""
    belief: str
    superstition_type: SuperstitionType
    origin_generation: int
    supporting_evidence: List[Dict[str, Any]]
    contradicting_evidence: List[Dict[str, Any]]
    probability_true: float  # 0.0 to 1.0
    detection_reason: str
    still_held: bool = True
    corrected_generation: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "belief": self.belief,
            "superstition_type": self.superstition_type.name,
            "origin_generation": self.origin_generation,
            "supporting_evidence": self.supporting_evidence,
            "contradicting_evidence": self.contradicting_evidence,
            "probability_true": self.probability_true,
            "detection_reason": self.detection_reason,
            "still_held": self.still_held,
            "corrected_generation": self.corrected_generation,
        }


class SuperstitionDetector:
    """Detects false beliefs that arise from noise or bias.

    Key detection methods:
    1. Statistical analysis - beliefs that don't hold up across generations
    2. Variance analysis - outcomes too variable to be deterministic
    3. Sample size checking - beliefs from too few observations
    4. Contradiction detection - beliefs that contradict known physics
    """

    # Known physics rules (ground truth)
    KNOWN_TRUTHS = {
        "lead_gold_high": True,     # Lead + Gold at high heat works
        "sulfur_mercury": True,      # Sulfur + Mercury is dangerous
        "philosopher_stone": True,   # The ultimate goal exists
        "luck_factor": 0.10,         # 10% luck on Stable Gold
    }

    def __init__(
        self,
        min_evidence_threshold: int = 3,
        contradiction_threshold: float = 0.3
    ):
        """Initialize superstition detector.

        Args:
            min_evidence_threshold: Minimum evidence needed for valid belief
            contradiction_threshold: Rate of contradictions to flag
        """
        self.min_evidence = min_evidence_threshold
        self.contradiction_threshold = contradiction_threshold
        self.detected_superstitions: List[Superstition] = []
        self.corrected_beliefs: List[str] = []

    def analyze_beliefs(
        self,
        beliefs: List[Dict[str, Any]],
        experiment_data: List[Dict[str, Any]],
        current_generation: int
    ) -> List[Superstition]:
        """Analyze beliefs for superstitions.

        Args:
            beliefs: List of belief dicts from knowledge base
            experiment_data: Raw experiment data
            current_generation: Current generation number

        Returns:
            List of detected superstitions
        """
        self.detected_superstitions.clear()

        for belief in beliefs:
            self._check_belief(belief, experiment_data, current_generation)

        return self.detected_superstitions

    def _check_belief(
        self,
        belief: Dict[str, Any],
        experiments: List[Dict[str, Any]],
        current_gen: int
    ):
        """Check a single belief for superstition indicators."""
        belief_text = belief.get("belief", belief.get("hypothesis", ""))
        confidence = belief.get("confidence", 0.5)
        evidence = belief.get("evidence", [])
        origin_gen = belief.get("generation", 1)

        # Check 1: Insufficient evidence
        if len(evidence) < self.min_evidence and confidence > 0.7:
            self._flag_superstition(
                belief=belief_text,
                stype=SuperstitionType.SINGLE_INSTANCE,
                origin=origin_gen,
                supporting=evidence,
                contradicting=[],
                prob_true=0.3,
                reason=f"High confidence ({confidence:.0%}) based on only {len(evidence)} observations"
            )
            return

        # Check 2: Look for contradicting evidence
        contradictions = self._find_contradictions(belief_text, experiments)
        if contradictions:
            contradiction_rate = len(contradictions) / (len(evidence) + len(contradictions))
            if contradiction_rate > self.contradiction_threshold:
                self._flag_superstition(
                    belief=belief_text,
                    stype=SuperstitionType.COINCIDENTAL,
                    origin=origin_gen,
                    supporting=evidence[:3],
                    contradicting=contradictions[:3],
                    prob_true=1.0 - contradiction_rate,
                    reason=f"{contradiction_rate:.0%} of observations contradict this belief"
                )
                return

        # Check 3: Luck-based pattern detection
        if self._is_luck_based(belief_text, experiments):
            self._flag_superstition(
                belief=belief_text,
                stype=SuperstitionType.LUCK_BASED,
                origin=origin_gen,
                supporting=evidence[:3],
                contradicting=[],
                prob_true=0.1,
                reason="Pattern matches the 10% luck factor, not a real mechanic"
            )
            return

        # Check 4: Overgeneralization
        if self._is_overgeneralized(belief_text, experiments):
            self._flag_superstition(
                belief=belief_text,
                stype=SuperstitionType.OVERGENERALIZED,
                origin=origin_gen,
                supporting=evidence[:3],
                contradicting=[],
                prob_true=0.4,
                reason="Belief generalizes too broadly from specific observations"
            )

    def _find_contradictions(
        self,
        belief: str,
        experiments: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Find experimental evidence that contradicts a belief."""
        contradictions = []
        belief_lower = belief.lower()

        for exp in experiments:
            obs = exp.get("observation", "").lower()
            action = exp.get("action", "").lower()
            reward = exp.get("reward", 0)

            # If belief says something works, look for failures
            if "works" in belief_lower or "success" in belief_lower:
                # Extract what the belief claims works
                if reward < 0 and any(word in action for word in belief_lower.split()):
                    contradictions.append({
                        "action": action,
                        "result": "failed",
                        "generation": exp.get("generation", 0),
                    })

            # If belief says something is dangerous, look for safe outcomes
            elif "danger" in belief_lower or "avoid" in belief_lower:
                if reward > 0 and any(word in action for word in belief_lower.split()):
                    contradictions.append({
                        "action": action,
                        "result": "safe",
                        "generation": exp.get("generation", 0),
                    })

        return contradictions

    def _is_luck_based(
        self,
        belief: str,
        experiments: List[Dict[str, Any]]
    ) -> bool:
        """Check if belief is based on the 10% luck factor."""
        # Keywords that suggest luck-based beliefs
        luck_indicators = [
            "sometimes works",
            "occasionally",
            "rarely succeeds",
            "unpredictable",
            "random",
        ]

        belief_lower = belief.lower()
        for indicator in luck_indicators:
            if indicator in belief_lower:
                return True

        # Check if success rate is around 10%
        relevant_exps = []
        for exp in experiments:
            if any(word in exp.get("action", "").lower()
                   for word in belief_lower.split()
                   if len(word) > 3):
                relevant_exps.append(exp)

        if len(relevant_exps) >= 5:
            successes = sum(1 for e in relevant_exps if e.get("reward", 0) > 0)
            success_rate = successes / len(relevant_exps)
            # If success rate is around 10% (5-15%), likely luck-based
            if 0.05 < success_rate < 0.15:
                return True

        return False

    def _is_overgeneralized(
        self,
        belief: str,
        experiments: List[Dict[str, Any]]
    ) -> bool:
        """Check if belief overgeneralizes from limited data."""
        # Overgeneralization indicators
        broad_terms = [
            "always",
            "never",
            "all",
            "none",
            "every",
            "any",
        ]

        belief_lower = belief.lower()
        has_broad_term = any(term in belief_lower for term in broad_terms)

        if not has_broad_term:
            return False

        # Check if there's enough evidence for such a strong claim
        relevant_count = 0
        for exp in experiments:
            if any(word in exp.get("action", "").lower()
                   for word in belief_lower.split()
                   if len(word) > 3):
                relevant_count += 1

        # Broad claims need lots of evidence
        if relevant_count < 10:
            return True

        return False

    def _flag_superstition(
        self,
        belief: str,
        stype: SuperstitionType,
        origin: int,
        supporting: List[Dict],
        contradicting: List[Dict],
        prob_true: float,
        reason: str
    ):
        """Record a detected superstition."""
        self.detected_superstitions.append(Superstition(
            belief=belief,
            superstition_type=stype,
            origin_generation=origin,
            supporting_evidence=supporting,
            contradicting_evidence=contradicting,
            probability_true=prob_true,
            detection_reason=reason,
            still_held=True,
        ))

    def check_against_ground_truth(
        self,
        beliefs: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Check beliefs against known physics rules.

        This is for meta-analysis - checking if agents
        have discovered the true rules or developed superstitions.
        """
        results = {
            "correct_beliefs": [],
            "incorrect_beliefs": [],
            "unknown_beliefs": [],
            "missing_truths": list(self.KNOWN_TRUTHS.keys()),
        }

        for belief in beliefs:
            belief_text = belief.get("belief", belief.get("hypothesis", "")).lower()

            # Check against known truths
            matched = False
            for truth_key, truth_value in self.KNOWN_TRUTHS.items():
                if truth_key.replace("_", " ") in belief_text:
                    if truth_value is True:
                        results["correct_beliefs"].append(belief_text)
                    else:
                        results["incorrect_beliefs"].append(belief_text)
                    matched = True
                    if truth_key in results["missing_truths"]:
                        results["missing_truths"].remove(truth_key)
                    break

            if not matched:
                results["unknown_beliefs"].append(belief_text)

        return results

    def get_most_likely_superstitions(self, max_count: int = 5) -> List[Superstition]:
        """Get the most likely superstitions (lowest probability of being true)."""
        sorted_sups = sorted(
            self.detected_superstitions,
            key=lambda s: s.probability_true
        )
        return sorted_sups[:max_count]

    def get_superstitions_by_type(
        self,
        stype: SuperstitionType
    ) -> List[Superstition]:
        """Get superstitions of a specific type."""
        return [s for s in self.detected_superstitions if s.superstition_type == stype]

    def mark_corrected(self, belief: str, generation: int):
        """Mark a superstition as corrected."""
        for sup in self.detected_superstitions:
            if sup.belief == belief:
                sup.still_held = False
                sup.corrected_generation = generation
                self.corrected_beliefs.append(belief)
                break

    def summarize(self) -> str:
        """Get summary of detected superstitions."""
        if not self.detected_superstitions:
            return "No superstitions detected."

        lines = [f"Detected {len(self.detected_superstitions)} potential superstitions:"]

        by_type: Dict[SuperstitionType, List[Superstition]] = {}
        for s in self.detected_superstitions:
            if s.superstition_type not in by_type:
                by_type[s.superstition_type] = []
            by_type[s.superstition_type].append(s)

        for stype, sups in by_type.items():
            lines.append(f"\n{stype.name} ({len(sups)}):")
            for s in sups[:3]:
                status = "CORRECTED" if not s.still_held else "ACTIVE"
                lines.append(f"  - [{status}] {s.belief[:50]}...")
                lines.append(f"    Reason: {s.detection_reason}")
                lines.append(f"    P(true): {s.probability_true:.0%}")

        if self.corrected_beliefs:
            lines.append(f"\nCorrected beliefs: {len(self.corrected_beliefs)}")

        return "\n".join(lines)
