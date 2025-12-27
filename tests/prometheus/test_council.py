"""Tests for council components."""

import pytest
from prometheus.council.debate import DebateManager, DebateConfig, DebatePhase
from prometheus.council.transcript import DebateTranscript, StatementType, Statement


class TestDebatePhase:
    """Tests for DebatePhase enum."""

    def test_phases_exist(self):
        """Test all phases are defined."""
        assert DebatePhase.OPENING is not None
        assert DebatePhase.CROSS_EXAMINATION is not None
        assert DebatePhase.CLOSING is not None
        assert DebatePhase.ARCHIVIST_DELIBERATION is not None
        assert DebatePhase.SYNTHESIS is not None


class TestDebateConfig:
    """Tests for DebateConfig."""

    def test_default_config(self):
        """Test default configuration values."""
        config = DebateConfig()
        assert config.max_cross_exam_rounds == 3
        assert config.enable_closing_arguments is True
        assert config.enable_statistician is True
        assert config.statistician_min_generations == 3

    def test_custom_config(self):
        """Test custom configuration."""
        config = DebateConfig(
            max_cross_exam_rounds=5,
            enable_closing_arguments=False,
            statistician_min_generations=10,
        )
        assert config.max_cross_exam_rounds == 5
        assert config.enable_closing_arguments is False

    def test_to_dict(self):
        """Test config serialization."""
        config = DebateConfig()
        data = config.to_dict()
        assert "max_cross_exam_rounds" in data
        assert "enable_statistician" in data


class TestDebateManager:
    """Tests for DebateManager."""

    def test_create_manager(self):
        """Test manager creation."""
        manager = DebateManager()
        assert manager.current_phase == DebatePhase.OPENING
        assert len(manager.rounds) == 0

    def test_start_opening_phase(self):
        """Test starting opening phase."""
        manager = DebateManager()
        round_obj = manager.start_opening_phase()

        assert round_obj.round_number == 1
        assert round_obj.phase == DebatePhase.OPENING
        assert len(manager.rounds) == 1

    def test_start_cross_examination(self):
        """Test starting cross-examination."""
        manager = DebateManager()
        manager.start_opening_phase()
        round_obj = manager.start_cross_examination()

        assert round_obj.round_number == 2
        assert round_obj.phase == DebatePhase.CROSS_EXAMINATION

    def test_should_continue_cross_exam(self):
        """Test cross-examination continuation check."""
        config = DebateConfig(max_cross_exam_rounds=2)
        manager = DebateManager(config)

        assert manager.should_continue_cross_exam() is True

        manager.start_opening_phase()
        manager.start_cross_examination()
        assert manager.should_continue_cross_exam() is True

        manager.start_cross_examination()
        assert manager.should_continue_cross_exam() is False

    def test_should_activate_statistician(self):
        """Test statistician activation check."""
        config = DebateConfig(
            enable_statistician=True,
            statistician_min_generations=3,
        )
        manager = DebateManager(config)

        assert manager.should_activate_statistician(1) is False
        assert manager.should_activate_statistician(2) is False
        assert manager.should_activate_statistician(3) is True
        assert manager.should_activate_statistician(10) is True

    def test_should_activate_historian(self):
        """Test historian activation check."""
        config = DebateConfig(
            enable_historian=True,
            historian_min_generations=5,
        )
        manager = DebateManager(config)

        assert manager.should_activate_historian(1) is False
        assert manager.should_activate_historian(5) is True
        assert manager.should_activate_historian(10) is True

    def test_should_activate_philosopher(self):
        """Test philosopher activation check."""
        config = DebateConfig(
            enable_philosopher=True,
            philosopher_on_conflict=True,
        )
        manager = DebateManager(config)

        assert manager.should_activate_philosopher(has_conflict=False) is False
        assert manager.should_activate_philosopher(has_conflict=True) is True

    def test_phase_transitions(self):
        """Test complete phase transition flow."""
        manager = DebateManager()

        # Opening
        manager.start_opening_phase()
        assert manager.current_phase == DebatePhase.OPENING

        # Cross-exam
        manager.start_cross_examination()
        assert manager.current_phase == DebatePhase.CROSS_EXAMINATION

        # Closing
        manager.start_closing_phase()
        assert manager.current_phase == DebatePhase.CLOSING

        # Archivist deliberation
        manager.start_archivist_deliberation()
        assert manager.current_phase == DebatePhase.ARCHIVIST_DELIBERATION

        # Synthesis
        manager.start_synthesis()
        assert manager.current_phase == DebatePhase.SYNTHESIS

    def test_get_debate_summary(self):
        """Test debate summary generation."""
        manager = DebateManager()
        manager.start_opening_phase()

        summary = manager.get_debate_summary()
        assert "Round 1" in summary or "(No debate yet)" in summary

    def test_reset(self):
        """Test manager reset."""
        manager = DebateManager()
        manager.start_opening_phase()
        manager.start_cross_examination()

        manager.reset()
        assert len(manager.rounds) == 0
        assert manager.current_phase == DebatePhase.OPENING


class TestStatement:
    """Tests for Statement dataclass."""

    def test_create_statement(self):
        """Test statement creation."""
        stmt = Statement(
            speaker="The Scientist",
            speaker_role="scientist",
            statement_type=StatementType.OPENING,
            round_number=1,
            content="This is my opening statement.",
        )
        assert stmt.speaker == "The Scientist"
        assert stmt.statement_type == StatementType.OPENING

    def test_to_dict(self):
        """Test statement serialization."""
        stmt = Statement(
            speaker="Test",
            speaker_role="test",
            statement_type=StatementType.CROSS_EXAM,
            round_number=2,
            content="Content",
        )
        data = stmt.to_dict()
        assert data["speaker"] == "Test"
        assert data["statement_type"] == "cross_examination"

    def test_from_dict(self):
        """Test statement deserialization."""
        data = {
            "speaker": "Test",
            "speaker_role": "test",
            "statement_type": "opening",
            "round_number": 1,
            "content": "Content",
            "timestamp": "2024-01-01T00:00:00",
            "metadata": {},
        }
        stmt = Statement.from_dict(data)
        assert stmt.speaker == "Test"
        assert stmt.statement_type == StatementType.OPENING


class TestDebateTranscript:
    """Tests for DebateTranscript."""

    def test_create_transcript(self):
        """Test transcript creation."""
        transcript = DebateTranscript(generation=1, topic="Test Topic")
        assert transcript.generation == 1
        assert transcript.topic == "Test Topic"
        assert len(transcript.statements) == 0

    def test_add_statement(self):
        """Test adding statements."""
        transcript = DebateTranscript(generation=1, topic="Test")
        stmt = transcript.add_statement(
            speaker="Scientist",
            speaker_role="scientist",
            statement_type=StatementType.OPENING,
            content="My opening statement",
        )
        assert len(transcript.statements) == 1
        assert stmt.content == "My opening statement"

    def test_add_decision(self):
        """Test adding decisions."""
        transcript = DebateTranscript(generation=1, topic="Test")
        decision = transcript.add_decision(
            topic="Recipe inclusion",
            decision="Include the recipe",
            reasoning="Evidence supports it",
            made_by="Archivist",
            confidence=0.85,
        )
        assert len(transcript.decisions) == 1
        assert decision.confidence == 0.85

    def test_next_round(self):
        """Test round progression."""
        transcript = DebateTranscript(generation=1, topic="Test")
        assert transcript._current_round == 0

        transcript.next_round()
        assert transcript._current_round == 1

        transcript.add_statement("A", "a", StatementType.CROSS_EXAM, "content")
        assert transcript.statements[0].round_number == 1

    def test_finalize(self):
        """Test transcript finalization."""
        transcript = DebateTranscript(generation=1, topic="Test")
        assert transcript.end_time is None

        transcript.finalize()
        assert transcript.end_time is not None

    def test_get_statements_by_speaker(self):
        """Test filtering by speaker."""
        transcript = DebateTranscript(generation=1, topic="Test")
        transcript.add_statement("A", "a", StatementType.OPENING, "content A")
        transcript.add_statement("B", "b", StatementType.OPENING, "content B")
        transcript.add_statement("A", "a", StatementType.CROSS_EXAM, "content A2")

        a_statements = transcript.get_statements_by_speaker("A")
        assert len(a_statements) == 2

    def test_get_statements_by_type(self):
        """Test filtering by type."""
        transcript = DebateTranscript(generation=1, topic="Test")
        transcript.add_statement("A", "a", StatementType.OPENING, "o1")
        transcript.add_statement("B", "b", StatementType.OPENING, "o2")
        transcript.add_statement("A", "a", StatementType.CROSS_EXAM, "c1")

        openings = transcript.get_statements_by_type(StatementType.OPENING)
        assert len(openings) == 2

    def test_get_formatted_transcript(self):
        """Test formatted output."""
        transcript = DebateTranscript(generation=1, topic="Test Topic")
        transcript.add_statement("A", "a", StatementType.OPENING, "Opening content")

        formatted = transcript.get_formatted_transcript()
        assert "Generation 1" in formatted
        assert "Test Topic" in formatted
        assert "Opening content" in formatted

    def test_get_summary(self):
        """Test summary generation."""
        transcript = DebateTranscript(generation=1, topic="Test")
        transcript.add_statement("A", "a", StatementType.OPENING, "c1")
        transcript.add_statement("B", "b", StatementType.OPENING, "c2")

        summary = transcript.get_summary()
        assert "Test" in summary
        assert "2" in summary or "Statements" in summary

    def test_to_dict_and_back(self):
        """Test serialization roundtrip."""
        transcript = DebateTranscript(generation=1, topic="Test")
        transcript.add_statement("A", "a", StatementType.OPENING, "content")
        transcript.add_decision("topic", "decision", "reason", "maker", confidence=0.9)
        transcript.finalize()

        data = transcript.to_dict()
        restored = DebateTranscript.from_dict(data)

        assert restored.generation == transcript.generation
        assert len(restored.statements) == len(transcript.statements)
        assert len(restored.decisions) == len(transcript.decisions)

    def test_to_json(self):
        """Test JSON serialization."""
        transcript = DebateTranscript(generation=1, topic="Test")
        transcript.add_statement("A", "a", StatementType.OPENING, "content")

        json_str = transcript.to_json()
        assert '"generation": 1' in json_str
        assert '"topic": "Test"' in json_str
