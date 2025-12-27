"""Debate behavior for council members."""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from enum import Enum

from ..base import BaseAgent, AgentMessage


class DebatePhase(Enum):
    """Phases of a council debate."""
    OPENING = "opening"
    CROSS_EXAMINATION = "cross_examination"
    CLOSING = "closing"
    CLARIFICATION = "clarification"


@dataclass
class DebateContext:
    """Context provided to debate participants."""
    life_log_summary: str
    current_manual: str
    previous_statements: List[Dict[str, str]]
    topic: str
    phase: DebatePhase
    round_number: int


class DebateBehavior:
    """Implements debate participation for council members.

    This behavior provides structured prompts for:
    - Opening statements
    - Cross-examination (responding to opponents)
    - Closing arguments
    - Answering clarifying questions

    Council members use this to participate in multi-turn debates.
    """

    OPENING_PROMPT = """You are participating in a Council debate about knowledge transfer.

TOPIC: {topic}

LIFE LOG SUMMARY:
{life_log_summary}

CURRENT MANUAL:
{current_manual}

As {role_name} with a {perspective} perspective, provide your opening statement.
Focus on the aspects most relevant to your role:
{role_focus}

Your opening statement should be 2-3 paragraphs addressing:
1. Key observations from the life log
2. What should be added/changed in the manual
3. Your main argument for this position

OPENING STATEMENT:"""

    CROSS_EXAM_PROMPT = """The debate continues. You must respond to your opponent's argument.

TOPIC: {topic}

YOUR PREVIOUS STATEMENT:
{your_statement}

OPPONENT ({opponent_name}) SAID:
{opponent_statement}

As {role_name}, respond to their points:
1. What do you agree with (if anything)?
2. What do you disagree with and why?
3. What evidence supports your position?

Keep your response focused and under 2 paragraphs.

YOUR RESPONSE:"""

    CLOSING_PROMPT = """The debate is concluding. Summarize your final position.

TOPIC: {topic}

DEBATE SO FAR:
{debate_summary}

As {role_name}, provide your closing argument:
1. Your main recommendation for the manual
2. Key points that support this
3. Any concessions to valid opposing points

Keep your closing under 2 paragraphs.

CLOSING ARGUMENT:"""

    CLARIFICATION_PROMPT = """The Archivist has a clarifying question for you.

TOPIC: {topic}

YOUR PREVIOUS STATEMENTS:
{your_statements}

ARCHIVIST'S QUESTION:
{question}

Provide a clear, direct answer.

YOUR ANSWER:"""

    def __init__(self, agent: BaseAgent, perspective: str, role_focus: str):
        """Initialize debate behavior.

        Args:
            agent: The agent using this behavior
            perspective: The agent's perspective (e.g., "optimistic", "cautious")
            role_focus: What this agent focuses on in debates
        """
        self.agent = agent
        self.perspective = perspective
        self.role_focus = role_focus
        self.statements: List[AgentMessage] = []

    def opening_statement(self, context: DebateContext) -> AgentMessage:
        """Generate an opening statement.

        Args:
            context: The debate context

        Returns:
            The opening statement message
        """
        prompt = self.OPENING_PROMPT.format(
            topic=context.topic,
            life_log_summary=context.life_log_summary,
            current_manual=context.current_manual,
            role_name=self.agent.name,
            perspective=self.perspective,
            role_focus=self.role_focus,
        )

        message = self.agent.generate(
            prompt=prompt,
            message_type="opening_statement",
            temperature=0.7,
            max_tokens=600
        )

        self.statements.append(message)
        return message

    def cross_examine(
        self,
        context: DebateContext,
        opponent_name: str,
        opponent_statement: str
    ) -> AgentMessage:
        """Respond to an opponent's statement.

        Args:
            context: The debate context
            opponent_name: Name of the opponent
            opponent_statement: Their statement to respond to

        Returns:
            The cross-examination response
        """
        # Get our last statement
        your_statement = ""
        if self.statements:
            your_statement = self.statements[-1].content

        prompt = self.CROSS_EXAM_PROMPT.format(
            topic=context.topic,
            your_statement=your_statement or "(No previous statement)",
            opponent_name=opponent_name,
            opponent_statement=opponent_statement,
            role_name=self.agent.name,
        )

        message = self.agent.generate(
            prompt=prompt,
            message_type="cross_examination",
            temperature=0.7,
            max_tokens=400
        )

        self.statements.append(message)
        return message

    def closing_argument(
        self,
        context: DebateContext,
        debate_summary: str
    ) -> AgentMessage:
        """Generate a closing argument.

        Args:
            context: The debate context
            debate_summary: Summary of the debate so far

        Returns:
            The closing argument message
        """
        prompt = self.CLOSING_PROMPT.format(
            topic=context.topic,
            debate_summary=debate_summary,
            role_name=self.agent.name,
        )

        message = self.agent.generate(
            prompt=prompt,
            message_type="closing_argument",
            temperature=0.6,
            max_tokens=400
        )

        self.statements.append(message)
        return message

    def answer_clarification(
        self,
        context: DebateContext,
        question: str
    ) -> AgentMessage:
        """Answer a clarifying question.

        Args:
            context: The debate context
            question: The question to answer

        Returns:
            The answer message
        """
        # Compile previous statements
        your_statements = "\n\n".join([s.content for s in self.statements])

        prompt = self.CLARIFICATION_PROMPT.format(
            topic=context.topic,
            your_statements=your_statements or "(No previous statements)",
            question=question,
        )

        message = self.agent.generate(
            prompt=prompt,
            message_type="clarification",
            temperature=0.5,
            max_tokens=300
        )

        self.statements.append(message)
        return message

    def get_all_statements(self) -> List[Dict[str, Any]]:
        """Get all statements made during debate.

        Returns:
            List of statement dictionaries
        """
        return [s.to_dict() for s in self.statements]

    def reset(self):
        """Reset debate state."""
        self.statements.clear()
