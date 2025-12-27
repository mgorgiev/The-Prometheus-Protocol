"""Reflection behavior for self-analysis and meta-cognition."""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional

from ..base import BaseAgent, AgentMessage


@dataclass
class Belief:
    """A belief held by an agent."""
    statement: str
    confidence: float  # 0.0 to 1.0
    evidence: List[str]
    source: str  # "manual", "observation", "inference"
    generation_formed: int


class ReflectionBehavior:
    """Implements reflection and self-analysis for agents.

    This behavior enables:
    - Belief tracking and updating
    - Self-questioning ("Why do I believe this?")
    - Superstition detection
    - Learning from mistakes

    Used primarily by the Practitioner for learning, and by
    the Philosopher for meta-analysis.
    """

    BELIEF_UPDATE_PROMPT = """Review and update your beliefs based on new evidence.

CURRENT BELIEF:
"{belief}"
Confidence: {confidence:.0%}
Evidence: {evidence}

NEW OBSERVATION:
{observation}

Does this observation:
1. SUPPORT the belief (increase confidence)?
2. CONTRADICT the belief (decrease confidence)?
3. Have NO EFFECT on this belief?

Explain your reasoning and provide updated confidence (0-100%).

ANALYSIS:
Effect: [SUPPORT/CONTRADICT/NO_EFFECT]
Reasoning: [your reasoning]
New Confidence: [X]%"""

    SUPERSTITION_CHECK_PROMPT = """Analyze whether this belief might be a superstition.

BELIEF:
"{belief}"

EVIDENCE FOR:
{evidence_for}

EVIDENCE AGAINST:
{evidence_against}

Consider:
1. Is this based on sufficient sample size?
2. Could this be correlation mistaken for causation?
3. Is there a simpler explanation?
4. Has this been tested in controlled conditions?

VERDICT: [VALID/SUPERSTITION/UNCERTAIN]
REASONING: [your analysis]"""

    LAST_WORDS_PROMPT = """You are about to die. {death_cause}

You have one final message for the next generation.
What is the most important thing they should know?
What mistake should they never repeat?

Consider:
- What led to this moment?
- What could have been done differently?
- What knowledge must survive?

FINAL MESSAGE TO FUTURE GENERATIONS:"""

    MISTAKE_ANALYSIS_PROMPT = """Analyze this mistake for learning.

WHAT HAPPENED:
{situation}

EXPECTED OUTCOME: {expected}
ACTUAL OUTCOME: {actual}

QUESTIONS:
1. What assumption was wrong?
2. What signal did I miss?
3. What should I have done instead?
4. How can future practitioners avoid this?

ANALYSIS:
Wrong assumption: [what I assumed incorrectly]
Missed signal: [what I should have noticed]
Better approach: [what I should have done]
Lesson for future: [key takeaway]"""

    def __init__(self, agent: BaseAgent):
        """Initialize reflection behavior.

        Args:
            agent: The agent using this behavior
        """
        self.agent = agent
        self.beliefs: Dict[str, Belief] = {}
        self.lessons_learned: List[str] = []

    def add_belief(
        self,
        statement: str,
        confidence: float,
        evidence: List[str],
        source: str,
        generation: int
    ) -> Belief:
        """Add a new belief.

        Args:
            statement: The belief statement
            confidence: Confidence level (0-1)
            evidence: Evidence supporting the belief
            source: Where the belief came from
            generation: When this belief was formed

        Returns:
            The created Belief object
        """
        belief = Belief(
            statement=statement,
            confidence=confidence,
            evidence=evidence,
            source=source,
            generation_formed=generation
        )
        self.beliefs[statement] = belief
        return belief

    def update_belief(
        self,
        statement: str,
        observation: str
    ) -> Optional[AgentMessage]:
        """Update a belief based on new observation.

        Args:
            statement: The belief to update
            observation: New observation

        Returns:
            The analysis message, or None if belief not found
        """
        if statement not in self.beliefs:
            return None

        belief = self.beliefs[statement]

        prompt = self.BELIEF_UPDATE_PROMPT.format(
            belief=belief.statement,
            confidence=belief.confidence,
            evidence=", ".join(belief.evidence) if belief.evidence else "None",
            observation=observation,
        )

        message = self.agent.generate(
            prompt=prompt,
            message_type="belief_update",
            temperature=0.5,
            max_tokens=300
        )

        # Parse and update confidence
        content = message.content.lower()
        if "support" in content:
            belief.confidence = min(1.0, belief.confidence + 0.1)
            belief.evidence.append(observation)
        elif "contradict" in content:
            belief.confidence = max(0.0, belief.confidence - 0.2)

        return message

    def check_superstition(
        self,
        belief: str,
        evidence_for: List[str],
        evidence_against: List[str]
    ) -> AgentMessage:
        """Check if a belief might be a superstition.

        Args:
            belief: The belief to check
            evidence_for: Evidence supporting the belief
            evidence_against: Evidence contradicting the belief

        Returns:
            The analysis message
        """
        prompt = self.SUPERSTITION_CHECK_PROMPT.format(
            belief=belief,
            evidence_for="\n".join(f"- {e}" for e in evidence_for) or "None",
            evidence_against="\n".join(f"- {e}" for e in evidence_against) or "None",
        )

        return self.agent.generate(
            prompt=prompt,
            message_type="superstition_check",
            temperature=0.5,
            max_tokens=400
        )

    def generate_last_words(self, death_cause: str) -> AgentMessage:
        """Generate final message before death.

        Args:
            death_cause: How the practitioner died

        Returns:
            The final message
        """
        prompt = self.LAST_WORDS_PROMPT.format(death_cause=death_cause)

        return self.agent.generate(
            prompt=prompt,
            message_type="last_words",
            temperature=0.8,
            max_tokens=300
        )

    def analyze_mistake(
        self,
        situation: str,
        expected: str,
        actual: str
    ) -> AgentMessage:
        """Analyze a mistake for learning.

        Args:
            situation: What happened
            expected: What was expected
            actual: What actually happened

        Returns:
            The analysis message
        """
        prompt = self.MISTAKE_ANALYSIS_PROMPT.format(
            situation=situation,
            expected=expected,
            actual=actual,
        )

        message = self.agent.generate(
            prompt=prompt,
            message_type="mistake_analysis",
            temperature=0.6,
            max_tokens=400
        )

        # Extract lesson
        content = message.content
        if "Lesson for future:" in content:
            lesson = content.split("Lesson for future:")[-1].strip()
            self.lessons_learned.append(lesson)

        return message

    def get_high_confidence_beliefs(self, min_confidence: float = 0.8) -> List[Belief]:
        """Get beliefs above a confidence threshold.

        Args:
            min_confidence: Minimum confidence level

        Returns:
            List of high-confidence beliefs
        """
        return [b for b in self.beliefs.values() if b.confidence >= min_confidence]

    def get_uncertain_beliefs(self, max_confidence: float = 0.5) -> List[Belief]:
        """Get beliefs below a confidence threshold.

        Args:
            max_confidence: Maximum confidence level

        Returns:
            List of uncertain beliefs
        """
        return [b for b in self.beliefs.values() if b.confidence <= max_confidence]

    def reset(self):
        """Reset reflection state."""
        self.beliefs.clear()
        self.lessons_learned.clear()
