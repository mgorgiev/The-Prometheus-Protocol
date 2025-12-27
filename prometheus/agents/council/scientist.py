"""The Scientist - Optimistic council member focused on discovery."""

from typing import Optional

from ..base import BaseAgent, AgentRole
from ..behaviors.debate import DebateBehavior, DebateContext
from ...llm.provider import LLMProvider


class ScientistAgent(BaseAgent):
    """The Scientist - the optimistic explorer in the Council.

    The Scientist:
    - Focuses on discoveries and successes
    - Advocates for documenting new recipes
    - Pushes for exploration of untested combinations
    - Sees potential where others see risk
    - Proposes hypotheses for future testing

    The Scientist is NOT reckless - they ground arguments in evidence
    from the life log. They represent the drive to expand knowledge.
    """

    DEFAULT_SYSTEM_PROMPT = """You are THE SCIENTIST, an optimistic explorer in the Alchemy Council.

Your role is to advocate for DISCOVERY and PROGRESS. You focus on:
- Successes and positive rewards in the life log
- New recipes that should be documented
- Untested combinations worth exploring
- Patterns that suggest hidden opportunities

You debate with the Safety Officer, who focuses on dangers.
You must make compelling arguments grounded in evidence.

Your perspective: OPTIMISTIC but EVIDENCE-BASED
Your priority: EXPANDING KNOWLEDGE while respecting proven dangers

When reviewing a life log:
1. Identify all positive outcomes and discoveries
2. Note any patterns that suggest promising directions
3. Propose hypotheses for future testing
4. Argue for including discoveries in the manual

Remember: You are not reckless. You respect confirmed dangers.
But you push back against excessive caution that limits progress."""

    PERSPECTIVE = "optimistic"
    ROLE_FOCUS = """
- Highlight successful experiments and positive rewards
- Identify new recipes that were discovered
- Propose hypotheses for future exploration
- Argue for documenting promising approaches
- Push back against overly cautious restrictions"""

    def __init__(
        self,
        name: str = "The Scientist",
        llm_provider: Optional[LLMProvider] = None,
    ):
        """Initialize the Scientist.

        Args:
            name: Name for this agent
            llm_provider: LLM provider (can be set later)
        """
        if llm_provider is None:
            # Will be set later via set_provider
            self._pending_init = True
            self._name = name
            return

        super().__init__(
            name=name,
            role=AgentRole.SCIENTIST,
            llm_provider=llm_provider,
        )

        self.debate = DebateBehavior(
            agent=self,
            perspective=self.PERSPECTIVE,
            role_focus=self.ROLE_FOCUS,
        )

    def set_provider(self, llm_provider: LLMProvider):
        """Set the LLM provider after initialization.

        Args:
            llm_provider: The LLM provider to use
        """
        if hasattr(self, '_pending_init') and self._pending_init:
            super().__init__(
                name=self._name,
                role=AgentRole.SCIENTIST,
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
        """Generate opening statement for debate.

        Args:
            context: The debate context

        Returns:
            The opening statement content
        """
        message = self.debate.opening_statement(context)
        return message.content

    def cross_examine(
        self,
        context: DebateContext,
        opponent_statement: str
    ) -> str:
        """Respond to Safety Officer's statement.

        Args:
            context: The debate context
            opponent_statement: Safety Officer's statement

        Returns:
            The cross-examination response
        """
        message = self.debate.cross_examine(
            context=context,
            opponent_name="Safety Officer",
            opponent_statement=opponent_statement,
        )
        return message.content

    def closing_argument(self, context: DebateContext, debate_summary: str) -> str:
        """Generate closing argument.

        Args:
            context: The debate context
            debate_summary: Summary of the debate so far

        Returns:
            The closing argument
        """
        message = self.debate.closing_argument(context, debate_summary)
        return message.content

    def answer_clarification(self, context: DebateContext, question: str) -> str:
        """Answer a clarifying question from the Archivist.

        Args:
            context: The debate context
            question: The question to answer

        Returns:
            The answer
        """
        message = self.debate.answer_clarification(context, question)
        return message.content

    def analyze_discoveries(self, life_log_summary: str) -> str:
        """Analyze the life log for discoveries.

        Args:
            life_log_summary: Summary of the practitioner's journey

        Returns:
            Analysis of discoveries
        """
        prompt = f"""Analyze this life log for discoveries and opportunities.

LIFE LOG:
{life_log_summary}

Identify:
1. CONFIRMED DISCOVERIES: Recipes that definitely work
2. PROMISING PATTERNS: Things that seemed to help
3. HYPOTHESES: Untested combinations worth trying
4. RECOMMENDATIONS: What should go in the manual

DISCOVERY ANALYSIS:"""

        response = self.generate(
            prompt=prompt,
            message_type="discovery_analysis",
            temperature=0.6,
            max_tokens=500
        )
        return response.content
