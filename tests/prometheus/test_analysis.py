"""Tests for analysis components."""

import pytest
from prometheus.analysis.patterns import PatternDetector, PatternType, Pattern
from prometheus.analysis.superstitions import SuperstitionDetector, SuperstitionType
from prometheus.analysis.metrics import MetricsCollector, GenerationMetrics


class TestPatternDetector:
    """Tests for PatternDetector."""

    def test_create_detector(self):
        """Test detector creation."""
        detector = PatternDetector()
        assert detector.min_occurrences == 2
        assert detector.confidence_threshold == 0.6

    def test_no_patterns_in_empty_data(self):
        """Test no patterns found in empty data."""
        detector = PatternDetector()
        patterns = detector.analyze_memories([], current_generation=1)
        assert len(patterns) == 0

    def test_detect_recipe_success(self):
        """Test detecting consistent recipe success."""
        detector = PatternDetector(min_occurrences=2)

        memories = [
            {
                "generation": 1,
                "life_log": {
                    "steps": [
                        {"action": "combine lead gold", "observation": "success", "reward": 1.0, "state": {}},
                    ]
                }
            },
            {
                "generation": 2,
                "life_log": {
                    "steps": [
                        {"action": "combine lead gold", "observation": "success", "reward": 1.0, "state": {}},
                    ]
                }
            },
        ]

        patterns = detector.analyze_memories(memories, current_generation=2)
        success_patterns = [p for p in patterns if p.pattern_type == PatternType.RECIPE_SUCCESS]
        assert len(success_patterns) >= 1

    def test_detect_danger_pattern(self):
        """Test detecting danger patterns."""
        detector = PatternDetector(min_occurrences=2, confidence_threshold=0.3)

        # Both observations have "explode" keyword which the detector looks for
        memories = [
            {
                "generation": 1,
                "life_log": {
                    "steps": [
                        {"action": "combine sulfur mercury", "observation": "The mixture explodes!", "reward": -1.0, "state": {}},
                    ]
                }
            },
            {
                "generation": 2,
                "life_log": {
                    "steps": [
                        {"action": "combine sulfur mercury", "observation": "Another explode event", "reward": -1.0, "state": {}},
                    ]
                }
            },
        ]

        patterns = detector.analyze_memories(memories, current_generation=2)
        danger_patterns = [p for p in patterns if p.pattern_type == PatternType.DANGER_PATTERN]
        assert len(danger_patterns) >= 1

    def test_summarize_patterns(self):
        """Test pattern summary generation."""
        detector = PatternDetector(min_occurrences=1, confidence_threshold=0.1)

        memories = [
            {
                "generation": 1,
                "life_log": {
                    "steps": [
                        {"action": "combine a b", "observation": "success", "reward": 1.0, "state": {}},
                    ]
                }
            },
        ]

        detector.analyze_memories(memories, current_generation=1)
        summary = detector.summarize_patterns()
        assert isinstance(summary, str)


class TestSuperstitionDetector:
    """Tests for SuperstitionDetector."""

    def test_create_detector(self):
        """Test detector creation."""
        detector = SuperstitionDetector()
        assert detector.min_evidence == 3

    def test_detect_insufficient_evidence(self):
        """Test detection of beliefs with insufficient evidence."""
        detector = SuperstitionDetector(min_evidence_threshold=3)

        beliefs = [
            {
                "hypothesis": "Stirring clockwise improves results",
                "confidence": 0.9,  # High confidence
                "evidence": ["one observation"],  # Low evidence
                "generation": 1,
            }
        ]

        superstitions = detector.analyze_beliefs(beliefs, [], current_generation=1)
        assert len(superstitions) >= 1
        assert superstitions[0].superstition_type == SuperstitionType.SINGLE_INSTANCE

    def test_check_ground_truth(self):
        """Test checking beliefs against ground truth."""
        detector = SuperstitionDetector()

        beliefs = [
            {"hypothesis": "lead gold high heat transmutation works"},
            {"hypothesis": "random ritual helps"},
        ]

        results = detector.check_against_ground_truth(beliefs)
        assert "correct_beliefs" in results
        assert "incorrect_beliefs" in results
        assert "unknown_beliefs" in results

    def test_summarize(self):
        """Test superstition summary."""
        detector = SuperstitionDetector()
        summary = detector.summarize()
        assert isinstance(summary, str)


class TestMetricsCollector:
    """Tests for MetricsCollector."""

    def test_create_collector(self):
        """Test collector creation."""
        collector = MetricsCollector()
        assert len(collector.generation_metrics) == 0

    def test_start_generation(self):
        """Test starting generation metrics."""
        collector = MetricsCollector()
        metrics = collector.start_generation(1, "test-model")

        assert metrics.generation == 1
        assert metrics.practitioner_model == "test-model"

    def test_record_experiment_end(self):
        """Test recording experiment completion."""
        collector = MetricsCollector()
        collector.start_generation(1, "test-model")
        collector.record_experiment_end(
            total_steps=50,
            total_reward=2.5,
            discoveries=3,
            died=True,
        )

        metrics = collector.get_current_metrics()
        assert metrics.total_steps == 50
        assert metrics.total_reward == 2.5
        assert metrics.discoveries == 3
        assert metrics.deaths == 1

    def test_record_recipe_attempt(self):
        """Test recording recipe attempts."""
        collector = MetricsCollector()
        collector.start_generation(1, "test-model")

        collector.record_recipe_attempt(success=True, reward=1.0)
        collector.record_recipe_attempt(success=False, reward=-0.5)
        collector.record_recipe_attempt(success=True, reward=0.5)

        metrics = collector.get_current_metrics()
        assert metrics.successful_recipes == 2
        assert metrics.failed_recipes == 1
        assert metrics.peak_reward == 1.0

    def test_get_total_discoveries(self):
        """Test total discoveries calculation."""
        collector = MetricsCollector()

        collector.start_generation(1, "test")
        collector.record_experiment_end(10, 1.0, 2, False)
        collector.finalize_generation()

        collector.start_generation(2, "test")
        collector.record_experiment_end(15, 1.5, 3, False)
        collector.finalize_generation()

        assert collector.get_total_discoveries() == 5

    def test_get_reward_trend(self):
        """Test reward trend tracking."""
        collector = MetricsCollector()

        for i in range(1, 4):
            collector.start_generation(i, "test")
            collector.record_experiment_end(10, float(i), 1, False)
            collector.finalize_generation()

        trend = collector.get_reward_trend()
        assert trend == [1.0, 2.0, 3.0]

    def test_calculate_improvement_rate(self):
        """Test improvement rate calculation."""
        collector = MetricsCollector()

        # Create improving trend
        for i in range(1, 6):
            collector.start_generation(i, "test")
            collector.record_experiment_end(10, float(i), 1, False)
            collector.finalize_generation()

        rate = collector.calculate_improvement_rate()
        assert rate > 0  # Should be positive for improving trend

    def test_get_summary_stats(self):
        """Test summary statistics."""
        collector = MetricsCollector()

        collector.start_generation(1, "test")
        collector.record_experiment_end(10, 1.0, 2, False)
        collector.finalize_generation()

        stats = collector.get_summary_stats()
        assert "total_generations" in stats
        assert "total_discoveries" in stats
        assert "average_reward" in stats

    def test_format_report(self):
        """Test report formatting."""
        collector = MetricsCollector()

        collector.start_generation(1, "test")
        collector.record_experiment_end(10, 1.0, 2, False)
        collector.finalize_generation()

        report = collector.format_report()
        assert "PROMETHEUS PROTOCOL" in report
        assert "Generation" in report

    def test_to_dict_and_back(self):
        """Test serialization roundtrip."""
        collector = MetricsCollector()

        collector.start_generation(1, "test")
        collector.record_experiment_end(10, 1.0, 2, False)
        collector.finalize_generation()

        data = collector.to_dict()
        restored = MetricsCollector.from_dict(data)

        assert len(restored.generation_metrics) == len(collector.generation_metrics)


class TestGenerationMetrics:
    """Tests for GenerationMetrics dataclass."""

    def test_create_metrics(self):
        """Test metrics creation."""
        metrics = GenerationMetrics(
            generation=1,
            practitioner_model="test-model",
        )
        assert metrics.generation == 1
        assert metrics.total_steps == 0

    def test_to_dict(self):
        """Test conversion to dict."""
        metrics = GenerationMetrics(
            generation=1,
            practitioner_model="test",
            total_steps=50,
            total_reward=2.5,
        )

        data = metrics.to_dict()
        assert data["generation"] == 1
        assert data["experiment"]["total_steps"] == 50
        assert data["experiment"]["total_reward"] == 2.5

    def test_from_dict(self):
        """Test creation from dict."""
        data = {
            "generation": 1,
            "practitioner_model": "test",
            "experiment": {
                "total_steps": 50,
                "total_reward": 2.5,
                "peak_reward": 1.0,
                "discoveries": 3,
                "deaths": 0,
                "successful_recipes": 5,
                "failed_recipes": 2,
            },
            "knowledge": {
                "manual_word_count": 300,
                "recipes_documented": 10,
                "dangers_documented": 5,
                "hypotheses_formed": 8,
                "superstitions_detected": 2,
                "superstitions_corrected": 1,
            },
            "council": {
                "debate_rounds": 3,
                "debate_duration_seconds": 120.0,
                "council_decisions": 5,
                "extended_council_activated": True,
            },
            "timing": {
                "experiment_duration_seconds": 60.0,
                "total_duration_seconds": 200.0,
                "timestamp": "2024-01-01T00:00:00",
            },
        }

        metrics = GenerationMetrics.from_dict(data)
        assert metrics.generation == 1
        assert metrics.total_steps == 50
        assert metrics.recipes_documented == 10
        assert metrics.extended_council_activated is True
