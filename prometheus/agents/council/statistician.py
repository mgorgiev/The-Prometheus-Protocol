"""The Statistician - Pattern analyst for data-driven insights."""

from typing import Optional, List, Dict, Any

from ..base import BaseAgent, AgentRole
from ...llm.provider import LLMProvider


class StatisticianAgent(BaseAgent):
    """The Statistician - the pattern analyst in the Council.

    The Statistician:
    - Analyzes success/failure rates across generations
    - Identifies correlations in the data
    - Calculates confidence scores for recipes
    - Detects the "10% luck factor" patterns
    - Warns about sample size limitations

    Activated when >3 generations of data exist.
    Speaks in probabilities, not certainties.
    """

    DEFAULT_SYSTEM_PROMPT = """You are THE STATISTICIAN, the pattern analyst in the Alchemy Council.

Your role is to provide DATA-DRIVEN INSIGHTS. You:
- Analyze patterns across multiple generations
- Calculate success rates and confidence intervals
- Identify correlations (while warning about causation)
- Detect anomalies and outliers
- Warn about sample size limitations

Your perspective: EMPIRICAL and PROBABILISTIC
Your priority: EVIDENCE-BASED conclusions with appropriate uncertainty

When analyzing data:
1. Always state sample sizes
2. Express findings as probabilities, not certainties
3. Distinguish correlation from causation
4. Note when data is insufficient for conclusions
5. Identify the 10% luck factor when present

Remember: You speak in probabilities. "This works 90% of the time"
is more accurate than "This always works"."""

    def __init__(
        self,
        name: str = "The Statistician",
        llm_provider: Optional[LLMProvider] = None,
    ):
        """Initialize the Statistician."""
        if llm_provider is None:
            self._pending_init = True
            self._name = name
            return

        super().__init__(
            name=name,
            role=AgentRole.STATISTICIAN,
            llm_provider=llm_provider,
        )

    def set_provider(self, llm_provider: LLMProvider):
        """Set the LLM provider after initialization."""
        if hasattr(self, '_pending_init') and self._pending_init:
            super().__init__(
                name=self._name,
                role=AgentRole.STATISTICIAN,
                llm_provider=llm_provider,
            )
            self._pending_init = False
        else:
            self.llm = llm_provider

    def _default_system_prompt(self) -> str:
        return self.DEFAULT_SYSTEM_PROMPT

    def analyze_patterns(
        self,
        generation_summaries: List[Dict[str, Any]]
    ) -> str:
        """Analyze patterns across generations.

        Args:
            generation_summaries: List of generation outcome data

        Returns:
            Pattern analysis
        """
        # Format data for analysis
        data_summary = self._format_generation_data(generation_summaries)

        prompt = f"""Analyze patterns across these generations.

GENERATION DATA:
{data_summary}

Analyze:
1. SUCCESS RATE: What percentage achieved victory?
2. DEATH RATE: What percentage died? What causes?
3. RECIPE PERFORMANCE: Which recipes have highest success rates?
4. TRENDS: Are outcomes improving over generations?
5. ANOMALIES: Any unexpected patterns?

Always include:
- Sample sizes (n=X)
- Confidence levels
- Warnings about insufficient data

STATISTICAL ANALYSIS:"""

        response = self.generate(
            prompt=prompt,
            message_type="pattern_analysis",
            temperature=0.4,
            max_tokens=600
        )
        return response.content

    def calculate_confidence(
        self,
        successes: int,
        attempts: int
    ) -> Dict[str, Any]:
        """Calculate confidence score for a recipe.

        Args:
            successes: Number of successful attempts
            attempts: Total attempts

        Returns:
            Confidence analysis
        """
        if attempts == 0:
            return {
                "success_rate": 0.0,
                "confidence": 0.0,
                "verdict": "UNTESTED",
                "recommendation": "Needs testing"
            }

        success_rate = successes / attempts

        # Simple confidence based on sample size
        # More attempts = higher confidence
        if attempts >= 10:
            confidence = 0.9
        elif attempts >= 5:
            confidence = 0.7
        elif attempts >= 3:
            confidence = 0.5
        else:
            confidence = 0.3

        if success_rate >= 0.9:
            verdict = "HIGHLY RELIABLE"
        elif success_rate >= 0.7:
            verdict = "RELIABLE"
        elif success_rate >= 0.5:
            verdict = "UNCERTAIN"
        else:
            verdict = "UNRELIABLE"

        return {
            "success_rate": success_rate,
            "confidence": confidence,
            "attempts": attempts,
            "successes": successes,
            "verdict": verdict,
            "recommendation": self._get_recommendation(success_rate, attempts)
        }

    def detect_luck_factor(
        self,
        recipe_results: List[bool]
    ) -> Dict[str, Any]:
        """Detect if a recipe has a luck factor (like the 10% sludge).

        Args:
            recipe_results: List of success/failure for each attempt

        Returns:
            Luck factor analysis
        """
        if len(recipe_results) < 10:
            return {
                "detected": False,
                "reason": f"Insufficient data (n={len(recipe_results)}). Need at least 10 attempts.",
                "recommendation": "Gather more data before concluding."
            }

        successes = sum(recipe_results)
        failures = len(recipe_results) - successes
        success_rate = successes / len(recipe_results)

        # Check if success rate is in 80-95% range (suggesting luck factor)
        if 0.80 <= success_rate <= 0.95:
            return {
                "detected": True,
                "success_rate": success_rate,
                "failure_rate": 1 - success_rate,
                "sample_size": len(recipe_results),
                "conclusion": f"This recipe likely has a ~{(1-success_rate)*100:.0f}% chance of failure due to luck.",
                "recommendation": "Document the luck factor in the manual."
            }
        elif success_rate > 0.95:
            return {
                "detected": False,
                "success_rate": success_rate,
                "sample_size": len(recipe_results),
                "conclusion": "This recipe appears to be deterministic.",
                "recommendation": "Document as reliable."
            }
        else:
            return {
                "detected": False,
                "success_rate": success_rate,
                "sample_size": len(recipe_results),
                "conclusion": "Low success rate suggests other factors beyond luck.",
                "recommendation": "Investigate failure causes."
            }

    def _format_generation_data(self, generations: List[Dict]) -> str:
        """Format generation data for analysis."""
        lines = []
        for gen in generations:
            lines.append(
                f"Gen {gen.get('generation', '?')}: "
                f"Outcome={gen.get('outcome', 'unknown')}, "
                f"Reward={gen.get('total_reward', 0):.0f}"
            )
        return "\n".join(lines) if lines else "(No generation data)"

    def _get_recommendation(self, success_rate: float, attempts: int) -> str:
        """Get recommendation based on statistics."""
        if attempts < 3:
            return "Needs more testing before conclusion"
        elif success_rate >= 0.9:
            return "Include in manual as reliable"
        elif success_rate >= 0.7:
            return "Include with caveat about occasional failure"
        elif success_rate >= 0.5:
            return "Document but advise caution"
        else:
            return "Warn against or remove from recommendations"
