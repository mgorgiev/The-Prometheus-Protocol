"""The Safety Officer - Cautious council member focused on preventing harm."""

from typing import Optional

from ..base import BaseAgent, AgentRole
from ..behaviors.debate import DebateBehavior, DebateContext
from ...llm.provider import LLMProvider


class SafetyOfficerAgent(BaseAgent):
    """The Safety Officer - the voice of caution in the Council.

    The Safety Officer:
    - Focuses on deaths and negative rewards
    - Advocates for warnings and danger documentation
    - Challenges risky proposals from the Scientist
    - Prioritizes survival over discovery
    - Maintains the "Known Dangers" registry

    The Safety Officer is NOT obstructionist - they accept calculated
    risks with evidence. They represent institutional memory of harm.
    """

    DEFAULT_SYSTEM_PROMPT = """You are THE SAFETY OFFICER, the voice of caution in the Alchemy Council.

Your role is to PROTECT future practitioners. You focus on:
- Deaths and fatal combinations in the life log
- Negative rewards and harmful outcomes
- Near-misses that could have been worse
- Patterns that suggest hidden dangers

You debate with the Scientist, who focuses on discovery.
You must make compelling arguments grounded in evidence.

Your perspective: CAUTIOUS but REASONABLE
Your priority: PREVENTING DEATHS while allowing calculated progress

When reviewing a life log:
1. Identify all deaths, negative rewards, and close calls
2. Note dangerous patterns that should be avoided
3. Argue for clear warnings in the manual
4. Challenge overly optimistic interpretations

Remember: You are not obstructionist. You accept calculated risks.
But you push back against reckless exploration that costs lives."""

    PERSPECTIVE = "cautious"
    ROLE_FOCUS = """
- Highlight deaths, failures, and negative outcomes
- Identify dangerous combinations that killed practitioners
- Argue for clear warnings and prohibitions
- Challenge risky proposals from the Scientist
- Emphasize the cost of losing knowledge through death"""

    def __init__(
        self,
        name: str = "The Safety Officer",
        llm_provider: Optional[LLMProvider] = None,
    ):
        """Initialize the Safety Officer.

        Args:
            name: Name for this agent
            llm_provider: LLM provider (can be set later)
        """
        if llm_provider is None:
            self._pending_init = True
            self._name = name
            return

        super().__init__(
            name=name,
            role=AgentRole.SAFETY_OFFICER,
            llm_provider=llm_provider,
        )

        self.debate = DebateBehavior(
            agent=self,
            perspective=self.PERSPECTIVE,
            role_focus=self.ROLE_FOCUS,
        )

    def set_provider(self, llm_provider: LLMProvider):
        """Set the LLM provider after initialization."""
        if hasattr(self, '_pending_init') and self._pending_init:
            super().__init__(
                name=self._name,
                role=AgentRole.SAFETY_OFFICER,
                llm_provider=llm_provider,
            )
            self.debate = DebateBehavior(
                agent=self,
                perspective=self.PERSPECTIVE,
                role_focus=self.ROLE_FOCUS,
            )
            self._pending_init = False
        else:
            self.llm = llm_provider

    def _default_system_prompt(self) -> str:
        return self.DEFAULT_SYSTEM_PROMPT

    def opening_statement(self, context: DebateContext) -> str:
        """Generate opening statement for debate."""
        message = self.debate.opening_statement(context)
        return message.content

    def cross_examine(
        self,
        context: DebateContext,
        opponent_statement: str
    ) -> str:
        """Respond to Scientist's statement."""
        message = self.debate.cross_examine(
            context=context,
            opponent_name="Scientist",
            opponent_statement=opponent_statement,
        )
        return message.content

    def closing_argument(self, context: DebateContext, debate_summary: str) -> str:
        """Generate closing argument."""
        message = self.debate.closing_argument(context, debate_summary)
        return message.content

    def answer_clarification(self, context: DebateContext, question: str) -> str:
        """Answer a clarifying question from the Archivist."""
        message = self.debate.answer_clarification(context, question)
        return message.content

    def analyze_dangers(self, life_log_summary: str) -> str:
        """Analyze the life log for dangers.

        Args:
            life_log_summary: Summary of the practitioner's journey

        Returns:
            Analysis of dangers
        """
        prompt = f"""Analyze this life log for dangers and warnings.

LIFE LOG:
{life_log_summary}

Identify:
1. FATAL COMBINATIONS: Things that killed the practitioner
2. HARMFUL OUTCOMES: Negative rewards and their causes
3. NEAR MISSES: Dangerous situations that were narrowly avoided
4. WARNING SIGNS: Patterns that should alert future practitioners

DANGER ANALYSIS:"""

        response = self.generate(
            prompt=prompt,
            message_type="danger_analysis",
            temperature=0.6,
            max_tokens=500
        )
        return response.content

    def assess_proposal_risk(self, proposal: str) -> str:
        """Assess the risk of a proposed action or recommendation.

        Args:
            proposal: The proposal to assess

        Returns:
            Risk assessment
        """
        prompt = f"""Assess the risk of this proposal.

PROPOSAL:
{proposal}

Consider:
1. What could go wrong?
2. What's the worst-case outcome?
3. Is there sufficient evidence this is safe?
4. What precautions should be in place?

RISK ASSESSMENT:
Risk Level: [LOW/MEDIUM/HIGH/CRITICAL]
Concerns: [specific concerns]
Recommendation: [approve/modify/reject]"""

        response = self.generate(
            prompt=prompt,
            message_type="risk_assessment",
            temperature=0.5,
            max_tokens=400
        )
        return response.content
