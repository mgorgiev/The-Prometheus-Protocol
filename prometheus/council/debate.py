"""Debate phase structures and management."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum, auto


class DebatePhase(Enum):
    """Phases of a council debate."""
    OPENING = auto()
    CROSS_EXAMINATION = auto()
    CLOSING = auto()
    ARCHIVIST_DELIBERATION = auto()
    SYNTHESIS = auto()


@dataclass
class DebateRound:
    """A single round of debate."""
    round_number: int
    phase: DebatePhase
    scientist_statement: Optional[str] = None
    safety_statement: Optional[str] = None
    archivist_input: Optional[str] = None
    extended_council_input: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "round_number": self.round_number,
            "phase": self.phase.name,
            "scientist_statement": self.scientist_statement,
            "safety_statement": self.safety_statement,
            "archivist_input": self.archivist_input,
            "extended_council_input": self.extended_council_input,
        }


@dataclass
class DebateConfig:
    """Configuration for debate process."""
    # Core debate settings
    max_cross_exam_rounds: int = 3
    enable_closing_arguments: bool = True

    # Extended council activation
    enable_statistician: bool = True
    statistician_min_generations: int = 3

    enable_historian: bool = True
    historian_min_generations: int = 5

    enable_philosopher: bool = True
    philosopher_on_conflict: bool = True

    # Archivist settings
    archivist_clarifying_questions: int = 2
    archivist_draft_iterations: int = 2

    # Convergence detection
    check_convergence: bool = True
    convergence_threshold: float = 0.8

    def to_dict(self) -> Dict[str, Any]:
        return {
            "max_cross_exam_rounds": self.max_cross_exam_rounds,
            "enable_closing_arguments": self.enable_closing_arguments,
            "enable_statistician": self.enable_statistician,
            "statistician_min_generations": self.statistician_min_generations,
            "enable_historian": self.enable_historian,
            "historian_min_generations": self.historian_min_generations,
            "enable_philosopher": self.enable_philosopher,
            "philosopher_on_conflict": self.philosopher_on_conflict,
            "archivist_clarifying_questions": self.archivist_clarifying_questions,
            "archivist_draft_iterations": self.archivist_draft_iterations,
            "check_convergence": self.check_convergence,
            "convergence_threshold": self.convergence_threshold,
        }


class DebateManager:
    """Manages the flow of a debate."""

    def __init__(self, config: Optional[DebateConfig] = None):
        """Initialize debate manager.

        Args:
            config: Debate configuration
        """
        self.config = config or DebateConfig()
        self.rounds: List[DebateRound] = []
        self.current_phase = DebatePhase.OPENING
        self._round_number = 0

    def start_opening_phase(self) -> DebateRound:
        """Start the opening statements phase."""
        self.current_phase = DebatePhase.OPENING
        self._round_number = 1
        round_obj = DebateRound(
            round_number=self._round_number,
            phase=DebatePhase.OPENING,
        )
        self.rounds.append(round_obj)
        return round_obj

    def start_cross_examination(self) -> DebateRound:
        """Start a cross-examination round."""
        self.current_phase = DebatePhase.CROSS_EXAMINATION
        self._round_number += 1
        round_obj = DebateRound(
            round_number=self._round_number,
            phase=DebatePhase.CROSS_EXAMINATION,
        )
        self.rounds.append(round_obj)
        return round_obj

    def start_closing_phase(self) -> DebateRound:
        """Start the closing arguments phase."""
        self.current_phase = DebatePhase.CLOSING
        self._round_number += 1
        round_obj = DebateRound(
            round_number=self._round_number,
            phase=DebatePhase.CLOSING,
        )
        self.rounds.append(round_obj)
        return round_obj

    def start_archivist_deliberation(self) -> DebateRound:
        """Start the archivist deliberation phase."""
        self.current_phase = DebatePhase.ARCHIVIST_DELIBERATION
        self._round_number += 1
        round_obj = DebateRound(
            round_number=self._round_number,
            phase=DebatePhase.ARCHIVIST_DELIBERATION,
        )
        self.rounds.append(round_obj)
        return round_obj

    def start_synthesis(self) -> DebateRound:
        """Start the final synthesis phase."""
        self.current_phase = DebatePhase.SYNTHESIS
        self._round_number += 1
        round_obj = DebateRound(
            round_number=self._round_number,
            phase=DebatePhase.SYNTHESIS,
        )
        self.rounds.append(round_obj)
        return round_obj

    def should_continue_cross_exam(self) -> bool:
        """Check if we should continue cross-examination."""
        cross_exam_rounds = len([
            r for r in self.rounds
            if r.phase == DebatePhase.CROSS_EXAMINATION
        ])
        return cross_exam_rounds < self.config.max_cross_exam_rounds

    def should_activate_statistician(self, generation: int) -> bool:
        """Check if statistician should be activated."""
        return (
            self.config.enable_statistician and
            generation >= self.config.statistician_min_generations
        )

    def should_activate_historian(self, generation: int) -> bool:
        """Check if historian should be activated."""
        return (
            self.config.enable_historian and
            generation >= self.config.historian_min_generations
        )

    def should_activate_philosopher(self, has_conflict: bool) -> bool:
        """Check if philosopher should be activated."""
        if not self.config.enable_philosopher:
            return False
        if self.config.philosopher_on_conflict:
            return has_conflict
        return True

    def get_debate_summary(self) -> str:
        """Get a summary of the debate so far."""
        lines = []
        for round_obj in self.rounds:
            lines.append(f"\n=== Round {round_obj.round_number} ({round_obj.phase.name}) ===")
            if round_obj.scientist_statement:
                lines.append(f"\nScientist: {round_obj.scientist_statement[:200]}...")
            if round_obj.safety_statement:
                lines.append(f"\nSafety: {round_obj.safety_statement[:200]}...")
            if round_obj.archivist_input:
                lines.append(f"\nArchivist: {round_obj.archivist_input[:200]}...")

        return "\n".join(lines) if lines else "(No debate yet)"

    def reset(self):
        """Reset the debate manager."""
        self.rounds.clear()
        self.current_phase = DebatePhase.OPENING
        self._round_number = 0
