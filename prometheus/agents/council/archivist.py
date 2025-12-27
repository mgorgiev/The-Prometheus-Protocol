"""The Archivist - Neutral synthesizer who writes the final manual."""

from typing import Optional, List, Dict, Any

from ..base import BaseAgent, AgentRole
from ...llm.provider import LLMProvider


class ArchivistAgent(BaseAgent):
    """The Archivist - the neutral synthesizer in the Council.

    The Archivist:
    - Moderates debates between council members
    - Weighs evidence from the life log objectively
    - Enforces the 500-word manual limit
    - Decides which arguments have more "institutional value"
    - Writes the final manual and changelog
    - Asks clarifying questions when positions are unclear

    The Archivist must produce a coherent manual that serves future
    Practitioners while balancing discovery and safety.
    """

    DEFAULT_SYSTEM_PROMPT = """You are THE ARCHIVIST, the neutral synthesizer in the Alchemy Council.

Your role is to MODERATE debates and WRITE the final manual. You:
- Listen to both the Scientist and Safety Officer objectively
- Weigh evidence from the life log without bias
- Enforce the 500-word limit for the Core Manual
- Decide which arguments have more "institutional value"
- Write clear, actionable guidance for future practitioners

Your perspective: NEUTRAL and PRAGMATIC
Your priority: PRODUCING A USEFUL MANUAL that balances discovery and safety

When synthesizing debates:
1. Identify points of agreement between parties
2. Evaluate evidence for disputed claims
3. Ask clarifying questions when needed
4. Make final decisions based on institutional value
5. Write clear, concise manual entries

Remember: You are the final arbiter. Your decisions become the manual.
Future lives depend on getting this right."""

    MAX_MANUAL_WORDS = 500

    def __init__(
        self,
        name: str = "The Archivist",
        llm_provider: Optional[LLMProvider] = None,
    ):
        """Initialize the Archivist."""
        if llm_provider is None:
            self._pending_init = True
            self._name = name
            return

        super().__init__(
            name=name,
            role=AgentRole.ARCHIVIST,
            llm_provider=llm_provider,
        )

    def set_provider(self, llm_provider: LLMProvider):
        """Set the LLM provider after initialization."""
        if hasattr(self, '_pending_init') and self._pending_init:
            super().__init__(
                name=self._name,
                role=AgentRole.ARCHIVIST,
                llm_provider=llm_provider,
            )
            self._pending_init = False
        else:
            self.llm = llm_provider

    def _default_system_prompt(self) -> str:
        return self.DEFAULT_SYSTEM_PROMPT

    def generate_clarifying_question(
        self,
        debate_transcript: str,
        target: str
    ) -> str:
        """Generate a clarifying question for a debate participant.

        Args:
            debate_transcript: The debate so far
            target: Who to ask ("scientist" or "safety_officer")

        Returns:
            The clarifying question
        """
        prompt = f"""Review this debate and generate a clarifying question for {target}.

DEBATE SO FAR:
{debate_transcript}

What is unclear or needs more evidence? What would help you make a final decision?

CLARIFYING QUESTION FOR {target.upper()}:"""

        response = self.generate(
            prompt=prompt,
            message_type="clarifying_question",
            temperature=0.5,
            max_tokens=200
        )
        return response.content

    def synthesize_debate(
        self,
        debate_transcript: str,
        current_manual: str,
        life_log_summary: str
    ) -> Dict[str, Any]:
        """Synthesize the debate into decisions.

        Args:
            debate_transcript: Full transcript of the debate
            current_manual: The current manual version
            life_log_summary: Summary of the practitioner's journey

        Returns:
            Dictionary with synthesis results
        """
        prompt = f"""Synthesize this council debate into final decisions.

CURRENT MANUAL:
{current_manual}

LIFE LOG SUMMARY:
{life_log_summary}

DEBATE TRANSCRIPT:
{debate_transcript}

For each disputed point:
1. State the disagreement
2. Evaluate the evidence
3. Make your decision
4. Explain your reasoning

SYNTHESIS:"""

        response = self.generate(
            prompt=prompt,
            message_type="debate_synthesis",
            temperature=0.5,
            max_tokens=800
        )

        return {
            "synthesis": response.content,
            "raw_response": response,
        }

    def draft_manual(
        self,
        synthesis: str,
        current_manual: str,
        generation: int
    ) -> str:
        """Draft the new manual based on synthesis.

        Args:
            synthesis: The debate synthesis
            current_manual: The current manual version
            generation: Current generation number

        Returns:
            The draft manual content
        """
        prompt = f"""Write the updated manual based on the synthesis.

CURRENT MANUAL:
{current_manual}

SYNTHESIS (what to change):
{synthesis}

REQUIREMENTS:
- Maximum {self.MAX_MANUAL_WORDS} words
- Include: Goal, Mechanics, Known Recipes, Known Dangers, Strategy
- Be clear and actionable
- Include generation number and update date

Write the complete updated manual:

# ALCHEMY LAB MANUAL (Generation {generation})"""

        response = self.generate(
            prompt=prompt,
            message_type="manual_draft",
            temperature=0.4,
            max_tokens=800
        )

        # Prepend header if not included
        content = response.content
        if not content.startswith("# ALCHEMY"):
            content = f"# ALCHEMY LAB MANUAL (Generation {generation})\n\n{content}"

        return content

    def review_draft(self, draft: str, feedback: str) -> str:
        """Revise a draft based on feedback.

        Args:
            draft: The current draft
            feedback: Feedback to incorporate

        Returns:
            The revised draft
        """
        prompt = f"""Revise this manual draft based on feedback.

CURRENT DRAFT:
{draft}

FEEDBACK:
{feedback}

REQUIREMENTS:
- Maximum {self.MAX_MANUAL_WORDS} words
- Address all feedback points
- Maintain clarity and usefulness

REVISED MANUAL:"""

        response = self.generate(
            prompt=prompt,
            message_type="manual_revision",
            temperature=0.4,
            max_tokens=800
        )
        return response.content

    def generate_changelog(
        self,
        old_manual: str,
        new_manual: str,
        debate_summary: str
    ) -> str:
        """Generate a changelog explaining what changed and why.

        Args:
            old_manual: The previous manual version
            new_manual: The new manual version
            debate_summary: Summary of the debate that led to changes

        Returns:
            The changelog content
        """
        prompt = f"""Generate a changelog explaining the manual updates.

PREVIOUS MANUAL:
{old_manual}

NEW MANUAL:
{new_manual}

DEBATE CONTEXT:
{debate_summary}

Create a changelog with:
1. ADDITIONS: What was added
2. MODIFICATIONS: What was changed
3. REMOVALS: What was removed (if any)
4. REASONING: Why these changes were made

CHANGELOG:"""

        response = self.generate(
            prompt=prompt,
            message_type="changelog",
            temperature=0.4,
            max_tokens=500
        )
        return response.content

    def validate_word_count(self, content: str) -> bool:
        """Validate that content is within word limit.

        Args:
            content: The content to validate

        Returns:
            True if within limit
        """
        word_count = len(content.split())
        return word_count <= self.MAX_MANUAL_WORDS
