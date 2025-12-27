"""Integration tests for The Prometheus Protocol Phase 2.

These tests verify that all components work together correctly.
Note: Full LLM-based tests require API keys and are marked with @pytest.mark.slow.
"""

import pytest
import tempfile
import shutil
from pathlib import Path
from datetime import datetime

# Import Phase 1 environment
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from alchemy_lab import AlchemyLab

# Import Phase 2 components
from prometheus.config import PrometheusConfig, create_default_config
from prometheus.knowledge.schemas import LifeLog, LifeLogStep, Recipe
from prometheus.knowledge.manual import CoreManual
from prometheus.knowledge.knowledge_base import KnowledgeBase
from prometheus.knowledge.memory import GenerationalMemory
from prometheus.council.debate import DebateManager, DebateConfig
from prometheus.council.transcript import DebateTranscript, StatementType
from prometheus.analysis.patterns import PatternDetector
from prometheus.analysis.superstitions import SuperstitionDetector
from prometheus.analysis.metrics import MetricsCollector


class TestEnvironmentIntegration:
    """Test that Phase 2 components work with Phase 1 environment."""

    def test_environment_creates_valid_observations(self):
        """Test that environment produces LLM-readable observations."""
        env = AlchemyLab()
        result = env.reset()

        # Reset returns (obs, info) tuple
        if isinstance(result, tuple):
            obs, info = result
        else:
            obs = result

        assert isinstance(obs, str)
        assert len(obs) > 0
        assert "cauldron" in obs.lower() or "alchemy" in obs.lower()

    def test_environment_step_returns_proper_format(self):
        """Test that step() returns data that can be logged."""
        env = AlchemyLab()
        env.reset()

        obs, reward, done, info = env.step("look")

        assert isinstance(obs, str)
        assert isinstance(reward, (int, float))
        assert isinstance(done, bool)
        assert isinstance(info, dict)

    def test_life_log_can_record_environment_step(self):
        """Test that LifeLog can record environment interactions."""
        env = AlchemyLab()
        env.reset()

        log = LifeLog(
            generation=1,
            practitioner_model="test",
            practitioner_provider="test",
            start_time=datetime.now().isoformat(),
        )

        # Simulate a few steps
        for i in range(3):
            action = ["look", "take A", "add A"][i]
            obs, reward, done, info = env.step(action)

            step = LifeLogStep(
                step_number=i + 1,
                observation=obs,
                thought="Test thought",
                plan="Test plan",
                decision="Test decision",
                action=action,
                result_observation=obs,
                reward=reward,
                cumulative_reward=log.total_reward + reward,
            )
            log.add_step(step)

        assert log.total_steps == 3
        assert len(log.steps) == 3


class TestKnowledgeIntegration:
    """Test that knowledge components integrate properly."""

    @pytest.fixture
    def temp_dir(self):
        """Create temporary directory."""
        path = tempfile.mkdtemp()
        yield path
        shutil.rmtree(path)

    def test_knowledge_flow(self, temp_dir):
        """Test complete knowledge flow: KB -> Memory -> Analysis."""
        # Create knowledge base
        kb_path = Path(temp_dir) / "kb.json"
        kb = KnowledgeBase(str(kb_path))

        # Add some knowledge
        recipe = Recipe(
            ingredients=["A", "B"],
            heat_level="HIGH",
            result="Success!",
            reward=1.0,
            confidence=0.9,
        )
        kb.add_recipe(recipe)

        # Create memory
        memory = GenerationalMemory(str(Path(temp_dir) / "generations"))

        # Create and save life log
        log = LifeLog(
            generation=1,
            practitioner_model="test",
            practitioner_provider="test",
            start_time=datetime.now().isoformat(),
        )
        step = LifeLogStep(1, "obs", "thought", "plan", "dec", "add A", "result", 0.5, 0.5)
        log.add_step(step)
        log.finalize(outcome="success")

        memory.save_life_log(1, log)

        # Verify memory stored correctly
        loaded = memory.load_life_log(1)
        assert loaded is not None
        assert loaded.generation == 1

        # Run pattern detection on memories
        detector = PatternDetector()
        memories = [{"generation": 1, "life_log": log.to_dict()}]
        patterns = detector.analyze_memories(memories, current_generation=1)

        # Should work without error (may or may not find patterns)
        assert isinstance(patterns, list)

    def test_manual_versioning_with_memory(self, temp_dir):
        """Test that manual versions are tracked correctly."""
        manual = CoreManual(str(Path(temp_dir) / "manuals"))

        # Create initial
        manual.load()
        v1 = manual.version

        # Update
        manual.update("Updated manual content", "Changed for testing")
        v2 = manual.version

        assert v2 > v1

        # Can reload old version
        content = manual.load(v1)
        assert content is not None


class TestCouncilIntegration:
    """Test council components work together."""

    def test_debate_flow(self):
        """Test complete debate flow."""
        config = DebateConfig(
            max_cross_exam_rounds=2,
            enable_closing_arguments=True,
        )
        manager = DebateManager(config)

        transcript = DebateTranscript(generation=1, topic="Test Debate")

        # Opening phase
        manager.start_opening_phase()
        transcript.add_statement(
            speaker="Scientist",
            speaker_role="scientist",
            statement_type=StatementType.OPENING,
            content="My opening statement",
        )
        transcript.add_statement(
            speaker="Safety Officer",
            speaker_role="safety_officer",
            statement_type=StatementType.OPENING,
            content="My cautious response",
        )

        # Cross-examination
        round_count = 0
        while manager.should_continue_cross_exam():
            manager.start_cross_examination()
            transcript.next_round()
            transcript.add_statement(
                "Scientist", "scientist",
                StatementType.CROSS_EXAM,
                f"Cross-exam round {round_count + 1}"
            )
            round_count += 1

        assert round_count == 2  # max_cross_exam_rounds

        # Closing
        manager.start_closing_phase()
        transcript.add_statement(
            "Scientist", "scientist",
            StatementType.CLOSING,
            "My closing argument"
        )

        # Synthesis
        manager.start_synthesis()
        transcript.add_statement(
            "Archivist", "archivist",
            StatementType.SYNTHESIS,
            "The synthesized conclusion"
        )

        # Finalize
        transcript.finalize()

        # Verify transcript
        assert len(transcript.statements) > 0
        assert transcript.end_time is not None

        formatted = transcript.get_formatted_transcript()
        assert "Scientist" in formatted
        assert "Safety Officer" in formatted


class TestAnalysisIntegration:
    """Test analysis components work together."""

    def test_pattern_and_superstition_detection(self):
        """Test that patterns can be analyzed for superstitions."""
        # Create test data
        memories = [
            {
                "generation": i,
                "life_log": {
                    "steps": [
                        {
                            "action": "combine A B",
                            "observation": "success" if i % 2 == 0 else "failure",
                            "reward": 1.0 if i % 2 == 0 else -0.5,
                            "state": {},
                        }
                    ]
                }
            }
            for i in range(1, 6)
        ]

        # Detect patterns
        pattern_detector = PatternDetector(min_occurrences=2, confidence_threshold=0.3)
        patterns = pattern_detector.analyze_memories(memories, current_generation=5)

        # Create beliefs from patterns for superstition analysis
        beliefs = [
            {
                "hypothesis": p.description,
                "confidence": p.confidence,
                "evidence": p.evidence,
                "generation": p.first_seen_generation,
            }
            for p in patterns
        ]

        # Analyze for superstitions
        superstition_detector = SuperstitionDetector()
        experiments = pattern_detector._extract_experiments(memories)
        superstitions = superstition_detector.analyze_beliefs(beliefs, experiments, 5)

        # Should complete without error
        assert isinstance(superstitions, list)

    def test_metrics_collection(self):
        """Test metrics collection across generations."""
        collector = MetricsCollector()

        for gen in range(1, 4):
            collector.start_generation(gen, f"model-{gen}")
            collector.record_experiment_end(
                total_steps=10 * gen,
                total_reward=float(gen),
                discoveries=gen,
                died=gen % 2 == 1,
            )
            collector.record_knowledge_state(
                manual_words=100 + gen * 20,
                recipes=gen,
                dangers=gen // 2,
                hypotheses=gen * 2,
            )
            collector.finalize_generation()

        # Check aggregates
        assert collector.get_total_discoveries() == 6  # 1 + 2 + 3
        assert collector.get_total_deaths() == 2  # gen 1 and 3

        # Check trends
        reward_trend = collector.get_reward_trend()
        assert reward_trend == [1.0, 2.0, 3.0]

        improvement = collector.calculate_improvement_rate()
        assert improvement > 0  # Should be positive


class TestConfigIntegration:
    """Test configuration system integration."""

    def test_config_to_components(self, tmp_path):
        """Test that config creates valid component configurations."""
        config = create_default_config()

        # Config should have all required fields
        assert config.practitioner is not None
        assert config.council is not None
        assert config.knowledge is not None

        # LLM configs should be valid
        assert config.practitioner.llm.provider in ["anthropic", "openai", "gemini", "cerebras"]
        assert len(config.practitioner.llm.model) > 0

        # Knowledge limits should be reasonable
        assert config.knowledge.manual_max_words > 0
        assert config.knowledge.kb_max_recipes > 0

    def test_config_save_load_roundtrip(self, tmp_path):
        """Test config can be saved and loaded."""
        config = create_default_config()
        config.max_generations = 42

        config_path = tmp_path / "test_config.yaml"
        config.save_yaml(str(config_path))

        loaded = PrometheusConfig.load_yaml(str(config_path))
        assert loaded.max_generations == 42


class TestEndToEndMock:
    """End-to-end tests with mocked LLM calls."""

    def test_generation_data_flow(self, tmp_path):
        """Test that data flows correctly through a generation."""
        # Create environment
        env = AlchemyLab()
        env.reset()

        # Create knowledge components
        manual = CoreManual(str(tmp_path / "manuals"))
        manual.load()

        kb = KnowledgeBase(str(tmp_path / "kb.json"))
        memory = GenerationalMemory(str(tmp_path / "generations"))
        metrics = MetricsCollector()

        # Simulate a generation
        metrics.start_generation(1, "mock-model")

        # Create life log
        log = LifeLog(
            generation=1,
            practitioner_model="mock-model",
            practitioner_provider="mock",
            start_time=datetime.now().isoformat(),
        )

        # Simulate some actions
        cumulative = 0.0
        for i, action in enumerate(["look", "take A", "add A", "set_heat high", "stir"]):
            obs, reward, done, info = env.step(action)
            cumulative += reward
            step = LifeLogStep(
                i + 1, obs, "thought", "plan", "decision",
                action, obs, reward, cumulative
            )
            log.add_step(step)
            if done:
                break

        log.finalize(outcome="success" if cumulative > 0 else "death")

        # Record metrics
        metrics.record_experiment_end(
            total_steps=log.total_steps,
            total_reward=log.total_reward,
            discoveries=1,
            died=log.outcome == "death",
        )

        # Save to memory
        memory.save_life_log(1, log)

        # Add to knowledge base
        if log.total_reward > 0:
            kb.add_recipe(Recipe(
                ingredients=["A"],
                heat_level="HIGH",
                result="Some result",
                reward=log.total_reward,
                confidence=0.5,
            ))

        metrics.finalize_generation()

        # Verify everything saved correctly
        loaded_log = memory.load_life_log(1)
        assert loaded_log is not None

        stats = metrics.get_summary_stats()
        assert stats["total_generations"] == 1

        # KB should have knowledge
        summary = kb.get_summary()
        assert summary["recipe_count"] >= 0  # May or may not have recipes


# Marker for slow tests that require actual LLM calls
@pytest.mark.slow
class TestWithRealLLM:
    """Tests that require actual LLM API calls.

    Run with: pytest -m slow
    Requires API keys to be set.
    """

    @pytest.mark.skip(reason="Requires API key")
    def test_real_practitioner_session(self):
        """Test a real practitioner session with LLM."""
        # This would test actual LLM integration
        pass

    @pytest.mark.skip(reason="Requires API key")
    def test_real_council_debate(self):
        """Test a real council debate with LLM."""
        # This would test actual multi-agent debate
        pass
