"""Council Session - Orchestrates the full multi-turn debate."""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from datetime import datetime

from .debate import DebateManager, DebateConfig, DebatePhase
from .transcript import DebateTranscript, StatementType
from ..agents.council.scientist import ScientistAgent
from ..agents.council.safety_officer import SafetyOfficerAgent
from ..agents.council.archivist import ArchivistAgent
from ..agents.council.statistician import StatisticianAgent
from ..agents.council.historian import HistorianAgent
from ..agents.council.philosopher import PhilosopherAgent
from ..agents.behaviors.debate import DebateContext
from ..llm.provider import LLMProvider


@dataclass
class CouncilConfig:
    """Configuration for the council session."""
    # LLM providers for each role
    scientist_provider: Optional[LLMProvider] = None
    safety_provider: Optional[LLMProvider] = None
    archivist_provider: Optional[LLMProvider] = None
    statistician_provider: Optional[LLMProvider] = None
    historian_provider: Optional[LLMProvider] = None
    philosopher_provider: Optional[LLMProvider] = None

    # Debate configuration
    debate_config: DebateConfig = field(default_factory=DebateConfig)

    # Session settings
    verbose: bool = False


@dataclass
class CouncilResult:
    """Result of a council session."""
    generation: int
    new_manual: str
    changelog: str
    transcript: DebateTranscript
    decisions: List[Dict[str, Any]]
    duration_seconds: float
    success: bool
    error: Optional[str] = None


class CouncilSession:
    """Orchestrates a complete council debate session.

    The session follows this flow:
    1. OPENING: Scientist and Safety Officer make opening statements
    2. CROSS-EXAMINATION: Multiple rounds of response and counter-response
    3. CLOSING: Both parties summarize their positions
    4. ARCHIVIST DELIBERATION: Archivist asks clarifying questions
    5. SYNTHESIS: Archivist writes new manual and changelog

    Extended council (Statistician, Historian, Philosopher) may be
    activated based on configuration and generation number.
    """

    def __init__(
        self,
        config: CouncilConfig,
        generation: int = 1,
    ):
        """Initialize the council session.

        Args:
            config: Council configuration
            generation: Current generation number
        """
        self.config = config
        self.generation = generation

        # Initialize core council
        self.scientist = ScientistAgent()
        self.safety_officer = SafetyOfficerAgent()
        self.archivist = ArchivistAgent()

        # Set providers
        if config.scientist_provider:
            self.scientist.set_provider(config.scientist_provider)
        if config.safety_provider:
            self.safety_officer.set_provider(config.safety_provider)
        if config.archivist_provider:
            self.archivist.set_provider(config.archivist_provider)

        # Initialize extended council (lazy - only when activated)
        self.statistician: Optional[StatisticianAgent] = None
        self.historian: Optional[HistorianAgent] = None
        self.philosopher: Optional[PhilosopherAgent] = None

        # Debate management
        self.debate_manager = DebateManager(config.debate_config)
        self.transcript: Optional[DebateTranscript] = None

    def _activate_extended_council(self):
        """Activate extended council members if needed."""
        if self.debate_manager.should_activate_statistician(self.generation):
            self.statistician = StatisticianAgent()
            if self.config.statistician_provider:
                self.statistician.set_provider(self.config.statistician_provider)

        if self.debate_manager.should_activate_historian(self.generation):
            self.historian = HistorianAgent()
            if self.config.historian_provider:
                self.historian.set_provider(self.config.historian_provider)

    def run(
        self,
        life_log_summary: str,
        current_manual: str,
        generation_memories: Optional[List[Dict]] = None,
    ) -> CouncilResult:
        """Run a complete council session.

        Args:
            life_log_summary: Summary of the practitioner's experiment
            current_manual: The current manual version
            generation_memories: Historical data for extended council

        Returns:
            CouncilResult with new manual and metadata
        """
        start_time = datetime.now()

        # Initialize transcript
        self.transcript = DebateTranscript(
            generation=self.generation,
            topic="Manual Update After Generation " + str(self.generation)
        )

        try:
            # Activate extended council if appropriate
            self._activate_extended_council()

            # Create debate context
            context = DebateContext(
                life_log_summary=life_log_summary,
                current_manual=current_manual,
                previous_statements=[],
                topic=f"Generation {self.generation} Manual Update",
                phase=DebatePhase.OPENING,
                round_number=1,
            )

            if self.config.verbose:
                print(f"\n{'='*60}")
                print(f"COUNCIL SESSION - Generation {self.generation}")
                print(f"{'='*60}\n")

            # Phase 1: Opening Statements
            self._run_opening_phase(context)

            # Phase 2: Cross-Examination
            self._run_cross_examination_phase(context)

            # Phase 3: Closing Arguments
            if self.config.debate_config.enable_closing_arguments:
                self._run_closing_phase(context)

            # Phase 4: Extended Council Input
            if self.statistician or self.historian or self.philosopher:
                self._run_extended_council_phase(context, generation_memories)

            # Phase 5: Archivist Deliberation
            self._run_archivist_deliberation(context)

            # Phase 6: Synthesis
            new_manual, changelog = self._run_synthesis(context, current_manual)

            # Finalize
            self.transcript.finalize()

            duration = (datetime.now() - start_time).total_seconds()

            return CouncilResult(
                generation=self.generation,
                new_manual=new_manual,
                changelog=changelog,
                transcript=self.transcript,
                decisions=[d.to_dict() for d in self.transcript.decisions],
                duration_seconds=duration,
                success=True,
            )

        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds()
            return CouncilResult(
                generation=self.generation,
                new_manual=current_manual,  # Keep old manual on error
                changelog="ERROR: Council session failed",
                transcript=self.transcript,
                decisions=[],
                duration_seconds=duration,
                success=False,
                error=str(e),
            )

    def _run_opening_phase(self, context: DebateContext):
        """Run the opening statements phase."""
        if self.config.verbose:
            print("--- OPENING STATEMENTS ---\n")

        self.debate_manager.start_opening_phase()
        context.phase = DebatePhase.OPENING

        # Scientist's opening
        scientist_opening = self.scientist.opening_statement(context)
        self.transcript.add_statement(
            speaker=self.scientist.name,
            speaker_role="scientist",
            statement_type=StatementType.OPENING,
            content=scientist_opening,
        )

        if self.config.verbose:
            print(f"SCIENTIST:\n{scientist_opening}\n")

        # Safety Officer's opening
        safety_opening = self.safety_officer.opening_statement(context)
        self.transcript.add_statement(
            speaker=self.safety_officer.name,
            speaker_role="safety_officer",
            statement_type=StatementType.OPENING,
            content=safety_opening,
        )

        if self.config.verbose:
            print(f"SAFETY OFFICER:\n{safety_opening}\n")

        # Update context
        context.previous_statements = [
            {"speaker": "scientist", "content": scientist_opening},
            {"speaker": "safety_officer", "content": safety_opening},
        ]

    def _run_cross_examination_phase(self, context: DebateContext):
        """Run cross-examination rounds."""
        if self.config.verbose:
            print("--- CROSS-EXAMINATION ---\n")

        context.phase = DebatePhase.CROSS_EXAMINATION

        round_num = 0
        while self.debate_manager.should_continue_cross_exam():
            round_num += 1
            self.debate_manager.start_cross_examination()
            context.round_number = round_num
            self.transcript.next_round()

            if self.config.verbose:
                print(f"Round {round_num}:\n")

            # Get last statements
            last_scientist = self._get_last_statement("scientist")
            last_safety = self._get_last_statement("safety_officer")

            # Scientist responds to Safety
            scientist_response = self.scientist.cross_examine(context, last_safety)
            self.transcript.add_statement(
                speaker=self.scientist.name,
                speaker_role="scientist",
                statement_type=StatementType.CROSS_EXAM,
                content=scientist_response,
            )

            if self.config.verbose:
                print(f"SCIENTIST:\n{scientist_response}\n")

            # Safety responds to Scientist
            safety_response = self.safety_officer.cross_examine(context, last_scientist)
            self.transcript.add_statement(
                speaker=self.safety_officer.name,
                speaker_role="safety_officer",
                statement_type=StatementType.CROSS_EXAM,
                content=safety_response,
            )

            if self.config.verbose:
                print(f"SAFETY OFFICER:\n{safety_response}\n")

    def _run_closing_phase(self, context: DebateContext):
        """Run closing arguments phase."""
        if self.config.verbose:
            print("--- CLOSING ARGUMENTS ---\n")

        self.debate_manager.start_closing_phase()
        context.phase = DebatePhase.CLOSING
        self.transcript.next_round()

        debate_summary = self.debate_manager.get_debate_summary()

        # Scientist closing
        scientist_closing = self.scientist.closing_argument(context, debate_summary)
        self.transcript.add_statement(
            speaker=self.scientist.name,
            speaker_role="scientist",
            statement_type=StatementType.CLOSING,
            content=scientist_closing,
        )

        if self.config.verbose:
            print(f"SCIENTIST:\n{scientist_closing}\n")

        # Safety closing
        safety_closing = self.safety_officer.closing_argument(context, debate_summary)
        self.transcript.add_statement(
            speaker=self.safety_officer.name,
            speaker_role="safety_officer",
            statement_type=StatementType.CLOSING,
            content=safety_closing,
        )

        if self.config.verbose:
            print(f"SAFETY OFFICER:\n{safety_closing}\n")

    def _run_extended_council_phase(
        self,
        context: DebateContext,
        memories: Optional[List[Dict]]
    ):
        """Run extended council input phase."""
        if self.config.verbose:
            print("--- EXTENDED COUNCIL ---\n")

        self.transcript.next_round()

        if self.statistician and memories:
            analysis = self.statistician.analyze_patterns(memories)
            self.transcript.add_statement(
                speaker=self.statistician.name,
                speaker_role="statistician",
                statement_type=StatementType.ANALYSIS,
                content=analysis,
            )
            if self.config.verbose:
                print(f"STATISTICIAN:\n{analysis}\n")

        if self.historian and memories:
            history = self.historian.analyze_history(
                memories,
                context.life_log_summary
            )
            self.transcript.add_statement(
                speaker=self.historian.name,
                speaker_role="historian",
                statement_type=StatementType.ANALYSIS,
                content=history,
            )
            if self.config.verbose:
                print(f"HISTORIAN:\n{history}\n")

        # Philosopher activated on conflict
        if self.philosopher:
            last_scientist = self._get_last_statement("scientist")
            last_safety = self._get_last_statement("safety_officer")

            if last_scientist and last_safety:
                questions = self.philosopher.question_council(
                    last_scientist, last_safety
                )
                self.transcript.add_statement(
                    speaker=self.philosopher.name,
                    speaker_role="philosopher",
                    statement_type=StatementType.QUESTION,
                    content=questions,
                )
                if self.config.verbose:
                    print(f"PHILOSOPHER:\n{questions}\n")

    def _run_archivist_deliberation(self, context: DebateContext):
        """Run archivist deliberation phase."""
        if self.config.verbose:
            print("--- ARCHIVIST DELIBERATION ---\n")

        self.debate_manager.start_archivist_deliberation()
        self.transcript.next_round()

        # Clarifying questions
        for i in range(self.config.debate_config.archivist_clarifying_questions):
            # Question for scientist
            question_sci = self.archivist.generate_clarifying_question(
                self.transcript.get_formatted_transcript(),
                "The Scientist"
            )
            self.transcript.add_statement(
                speaker=self.archivist.name,
                speaker_role="archivist",
                statement_type=StatementType.QUESTION,
                content=question_sci,
            )

            if self.config.verbose:
                print(f"ARCHIVIST TO SCIENTIST:\n{question_sci}\n")

            answer_sci = self.scientist.answer_clarification(context, question_sci)
            self.transcript.add_statement(
                speaker=self.scientist.name,
                speaker_role="scientist",
                statement_type=StatementType.CLARIFICATION,
                content=answer_sci,
            )

            if self.config.verbose:
                print(f"SCIENTIST:\n{answer_sci}\n")

    def _run_synthesis(
        self,
        context: DebateContext,
        current_manual: str
    ) -> tuple:
        """Run synthesis phase to produce new manual."""
        if self.config.verbose:
            print("--- SYNTHESIS ---\n")

        self.debate_manager.start_synthesis()
        self.transcript.next_round()

        # Synthesize the debate
        synthesis_result = self.archivist.synthesize_debate(
            self.transcript.get_formatted_transcript(),
            current_manual,
            context.life_log_summary,
        )
        synthesis = synthesis_result["synthesis"]

        self.transcript.add_statement(
            speaker=self.archivist.name,
            speaker_role="archivist",
            statement_type=StatementType.SYNTHESIS,
            content=synthesis,
        )

        if self.config.verbose:
            print(f"SYNTHESIS:\n{synthesis}\n")

        # Draft new manual
        new_manual = self.archivist.draft_manual(
            synthesis,
            current_manual,
            self.generation + 1  # Next generation's manual
        )

        if self.config.verbose:
            print(f"NEW MANUAL DRAFT:\n{new_manual[:500]}...\n")

        # Generate changelog
        changelog = self.archivist.generate_changelog(
            current_manual,
            new_manual,
            self.debate_manager.get_debate_summary(),
        )

        if self.config.verbose:
            print(f"CHANGELOG:\n{changelog}\n")

        # Record decision
        self.transcript.add_decision(
            topic="Manual Update",
            decision="Updated manual to version " + str(self.generation + 1),
            reasoning=synthesis,
            made_by=self.archivist.name,
            confidence=0.8,
        )

        return new_manual, changelog

    def _get_last_statement(self, role: str) -> str:
        """Get the last statement from a role."""
        statements = [
            s for s in self.transcript.statements
            if s.speaker_role == role
        ]
        return statements[-1].content if statements else ""
