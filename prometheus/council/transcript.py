"""Debate transcript management."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum
import json


class StatementType(Enum):
    """Types of statements in a debate."""
    OPENING = "opening"
    CROSS_EXAM = "cross_examination"
    CLOSING = "closing"
    CLARIFICATION = "clarification"
    SYNTHESIS = "synthesis"
    QUESTION = "question"
    ANALYSIS = "analysis"


@dataclass
class Statement:
    """A single statement in the debate."""
    speaker: str
    speaker_role: str
    statement_type: StatementType
    round_number: int
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "speaker": self.speaker,
            "speaker_role": self.speaker_role,
            "statement_type": self.statement_type.value,
            "round_number": self.round_number,
            "content": self.content,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Statement":
        data = dict(data)
        data["statement_type"] = StatementType(data["statement_type"])
        return cls(**data)


@dataclass
class Decision:
    """A decision made during the debate."""
    topic: str
    decision: str
    reasoning: str
    made_by: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    votes: Dict[str, bool] = field(default_factory=dict)
    confidence: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "topic": self.topic,
            "decision": self.decision,
            "reasoning": self.reasoning,
            "made_by": self.made_by,
            "timestamp": self.timestamp,
            "votes": self.votes,
            "confidence": self.confidence,
        }


class DebateTranscript:
    """Manages the complete transcript of a council debate."""

    def __init__(self, generation: int, topic: str):
        """Initialize transcript.

        Args:
            generation: Generation number
            topic: Main topic of debate
        """
        self.generation = generation
        self.topic = topic
        self.start_time = datetime.now().isoformat()
        self.end_time: Optional[str] = None

        self.statements: List[Statement] = []
        self.decisions: List[Decision] = []

        self._current_round = 0

    def add_statement(
        self,
        speaker: str,
        speaker_role: str,
        statement_type: StatementType,
        content: str,
        metadata: Optional[Dict] = None
    ) -> Statement:
        """Add a statement to the transcript.

        Args:
            speaker: Name of the speaker
            speaker_role: Role of the speaker
            statement_type: Type of statement
            content: The statement content
            metadata: Optional additional data

        Returns:
            The created Statement
        """
        statement = Statement(
            speaker=speaker,
            speaker_role=speaker_role,
            statement_type=statement_type,
            round_number=self._current_round,
            content=content,
            metadata=metadata or {},
        )
        self.statements.append(statement)
        return statement

    def add_decision(
        self,
        topic: str,
        decision: str,
        reasoning: str,
        made_by: str,
        votes: Optional[Dict[str, bool]] = None,
        confidence: float = 0.0
    ) -> Decision:
        """Add a decision to the transcript.

        Args:
            topic: What was decided
            decision: The decision
            reasoning: Why this decision
            made_by: Who made it
            votes: How each member voted
            confidence: Confidence level

        Returns:
            The created Decision
        """
        dec = Decision(
            topic=topic,
            decision=decision,
            reasoning=reasoning,
            made_by=made_by,
            votes=votes or {},
            confidence=confidence,
        )
        self.decisions.append(dec)
        return dec

    def next_round(self):
        """Move to the next round."""
        self._current_round += 1

    def finalize(self):
        """Finalize the transcript."""
        self.end_time = datetime.now().isoformat()

    def get_statements_by_speaker(self, speaker: str) -> List[Statement]:
        """Get all statements by a speaker."""
        return [s for s in self.statements if s.speaker == speaker]

    def get_statements_by_type(self, stmt_type: StatementType) -> List[Statement]:
        """Get all statements of a type."""
        return [s for s in self.statements if s.statement_type == stmt_type]

    def get_formatted_transcript(self) -> str:
        """Get a formatted text version of the transcript."""
        lines = [
            f"# Council Debate Transcript - Generation {self.generation}",
            f"Topic: {self.topic}",
            f"Started: {self.start_time}",
            "",
        ]

        current_round = -1
        for stmt in self.statements:
            if stmt.round_number != current_round:
                current_round = stmt.round_number
                lines.append(f"\n## Round {current_round}")
                lines.append("")

            lines.append(f"### {stmt.speaker} ({stmt.statement_type.value})")
            lines.append(stmt.content)
            lines.append("")

        if self.decisions:
            lines.append("\n## Decisions")
            for dec in self.decisions:
                lines.append(f"\n### {dec.topic}")
                lines.append(f"Decision: {dec.decision}")
                lines.append(f"Reasoning: {dec.reasoning}")
                lines.append(f"Confidence: {dec.confidence:.0%}")

        return "\n".join(lines)

    def get_summary(self) -> str:
        """Get a brief summary for context."""
        speaker_counts = {}
        for stmt in self.statements:
            speaker_counts[stmt.speaker] = speaker_counts.get(stmt.speaker, 0) + 1

        lines = [
            f"Debate on: {self.topic}",
            f"Statements: {len(self.statements)}",
            f"Decisions: {len(self.decisions)}",
            "Participants:",
        ]
        for speaker, count in speaker_counts.items():
            lines.append(f"  - {speaker}: {count} statements")

        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "generation": self.generation,
            "topic": self.topic,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "statements": [s.to_dict() for s in self.statements],
            "decisions": [d.to_dict() for d in self.decisions],
        }

    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DebateTranscript":
        """Create from dictionary."""
        transcript = cls(
            generation=data["generation"],
            topic=data["topic"],
        )
        transcript.start_time = data["start_time"]
        transcript.end_time = data.get("end_time")

        for s_data in data.get("statements", []):
            stmt = Statement.from_dict(s_data)
            transcript.statements.append(stmt)

        for d_data in data.get("decisions", []):
            dec = Decision(**d_data)
            transcript.decisions.append(dec)

        return transcript
