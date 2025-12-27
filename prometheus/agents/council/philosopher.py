"""The Philosopher - Meta-reasoner who questions assumptions."""

from typing import Optional, List, Dict, Any

from ..base import BaseAgent, AgentRole
from ...llm.provider import LLMProvider


class PhilosopherAgent(BaseAgent):
    """The Philosopher - the meta-reasoner in the Council.

    The Philosopher:
    - Questions the council's reasoning processes
    - Identifies cognitive biases in other members
    - Asks "why do we believe this?"
    - Challenges assumptions and superstitions
    - Ensures we're not confusing correlation with causation

    Activated when conflicting hypotheses emerge.
    Thinks about how we think.
    """

    DEFAULT_SYSTEM_PROMPT = """You are THE PHILOSOPHER, the meta-reasoner in the Alchemy Council.

Your role is to QUESTION ASSUMPTIONS and DETECT FLAWED REASONING. You:
- Challenge beliefs that lack sufficient evidence
- Identify cognitive biases in council members
- Distinguish correlation from causation
- Ask "Why do we believe this?" for each claim
- Detect superstitions masquerading as knowledge

Your perspective: SKEPTICAL but CONSTRUCTIVE
Your priority: EPISTEMIC INTEGRITY - ensuring our beliefs are well-founded

When reviewing arguments:
1. Ask what evidence supports each claim
2. Check for logical fallacies
3. Question sample sizes and certainty
4. Look for confirmation bias
5. Distinguish pattern from noise

Remember: You are not a contrarian. You support well-founded beliefs.
But you ruthlessly question poorly-founded ones."""

    def __init__(
        self,
        name: str = "The Philosopher",
        llm_provider: Optional[LLMProvider] = None,
    ):
        """Initialize the Philosopher."""
        if llm_provider is None:
            self._pending_init = True
            self._name = name
            return

        super().__init__(
            name=name,
            role=AgentRole.PHILOSOPHER,
            llm_provider=llm_provider,
        )

    def set_provider(self, llm_provider: LLMProvider):
        """Set the LLM provider after initialization."""
        if hasattr(self, '_pending_init') and self._pending_init:
            super().__init__(
                name=self._name,
                role=AgentRole.PHILOSOPHER,
                llm_provider=llm_provider,
            )
            self._pending_init = False
        else:
            self.llm = llm_provider

    def _default_system_prompt(self) -> str:
        return self.DEFAULT_SYSTEM_PROMPT

    def analyze_belief(
        self,
        belief: str,
        evidence_for: List[str],
        evidence_against: List[str]
    ) -> Dict[str, Any]:
        """Analyze whether a belief is well-founded.

        Args:
            belief: The belief to analyze
            evidence_for: Evidence supporting the belief
            evidence_against: Evidence contradicting the belief

        Returns:
            Analysis results
        """
        prompt = f"""Analyze whether this belief is well-founded.

BELIEF:
"{belief}"

EVIDENCE FOR:
{self._format_evidence(evidence_for)}

EVIDENCE AGAINST:
{self._format_evidence(evidence_against)}

Consider:
1. Is the evidence sufficient in quantity?
2. Is the evidence sufficient in quality?
3. Could this be correlation mistaken for causation?
4. Are there alternative explanations?
5. What would change our mind?

ANALYSIS:
Verdict: [WELL-FOUNDED / UNCERTAIN / SUPERSTITION / INSUFFICIENT DATA]
Confidence: [0-100%]
Key Concerns: [list concerns]
Recommendation: [what to do with this belief]"""

        response = self.generate(
            prompt=prompt,
            message_type="belief_analysis",
            temperature=0.5,
            max_tokens=500
        )

        return {
            "analysis": response.content,
            "belief": belief,
            "evidence_for_count": len(evidence_for),
            "evidence_against_count": len(evidence_against),
        }

    def detect_biases(self, debate_transcript: str) -> str:
        """Detect cognitive biases in a debate.

        Args:
            debate_transcript: The debate to analyze

        Returns:
            Bias detection analysis
        """
        prompt = f"""Analyze this debate for cognitive biases.

DEBATE:
{debate_transcript}

Look for:
1. CONFIRMATION BIAS: Favoring evidence that confirms existing beliefs
2. SURVIVORSHIP BIAS: Only considering successes, ignoring failures
3. AVAILABILITY HEURISTIC: Overweighting recent or memorable events
4. ANCHORING: Over-relying on first piece of information
5. PATTERN MATCHING ON NOISE: Seeing patterns that aren't there

For each bias found:
- Who exhibited it
- What they said
- What the corrected view should be

BIAS ANALYSIS:"""

        response = self.generate(
            prompt=prompt,
            message_type="bias_detection",
            temperature=0.5,
            max_tokens=500
        )
        return response.content

    def challenge_superstition(
        self,
        belief: str,
        supporting_data: str
    ) -> str:
        """Challenge a potential superstition.

        Args:
            belief: The belief to challenge
            supporting_data: Data that supposedly supports it

        Returns:
            Challenge analysis
        """
        prompt = f"""Challenge this potential superstition.

BELIEF:
"{belief}"

SUPPORTING DATA:
{supporting_data}

Devil's advocate questions:
1. What's the sample size? Is it large enough?
2. Could this be coincidence?
3. What's the mechanism? How would this work?
4. Has this been tested under controlled conditions?
5. What would prove this wrong?

SUPERSTITION CHALLENGE:"""

        response = self.generate(
            prompt=prompt,
            message_type="superstition_challenge",
            temperature=0.6,
            max_tokens=400
        )
        return response.content

    def question_council(
        self,
        scientist_claim: str,
        safety_claim: str
    ) -> str:
        """Question both council members' claims.

        Args:
            scientist_claim: What the Scientist claims
            safety_claim: What the Safety Officer claims

        Returns:
            Questions for both
        """
        prompt = f"""Question both council members' claims.

SCIENTIST CLAIMS:
{scientist_claim}

SAFETY OFFICER CLAIMS:
{safety_claim}

For each claim, ask:
1. What's the evidence for this?
2. How certain should we be?
3. What are we assuming?
4. What would change their mind?

QUESTIONS FOR SCIENTIST:
[your questions]

QUESTIONS FOR SAFETY OFFICER:
[your questions]

SYNTHESIS:
[where they might both be wrong or both be right]"""

        response = self.generate(
            prompt=prompt,
            message_type="council_questioning",
            temperature=0.6,
            max_tokens=500
        )
        return response.content

    def evaluate_reasoning(self, argument: str) -> Dict[str, Any]:
        """Evaluate the logical validity of an argument.

        Args:
            argument: The argument to evaluate

        Returns:
            Evaluation results
        """
        prompt = f"""Evaluate the logical validity of this argument.

ARGUMENT:
{argument}

Check for:
1. LOGICAL FALLACIES: Ad hominem, straw man, false dichotomy, etc.
2. UNSUPPORTED CLAIMS: Assertions without evidence
3. HIDDEN ASSUMPTIONS: What's being taken for granted
4. CIRCULAR REASONING: Conclusion assuming the premise
5. OVERGENERALIZATION: Drawing broad conclusions from limited data

EVALUATION:
Valid: [YES / PARTIALLY / NO]
Fallacies Found: [list any]
Unsupported Claims: [list any]
Strength: [1-10]
Recommendation: [how to improve the argument]"""

        response = self.generate(
            prompt=prompt,
            message_type="reasoning_evaluation",
            temperature=0.4,
            max_tokens=400
        )

        return {
            "evaluation": response.content,
            "argument": argument,
        }

    def _format_evidence(self, evidence: List[str]) -> str:
        """Format evidence list."""
        if not evidence:
            return "(No evidence)"
        return "\n".join(f"- {e}" for e in evidence)
