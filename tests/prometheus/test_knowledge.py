"""Tests for the knowledge system components."""

import pytest
import tempfile
import os
import shutil
from pathlib import Path
from datetime import datetime

from prometheus.knowledge.schemas import (
    LifeLog, LifeLogStep, Recipe, Hypothesis, Danger
)
from prometheus.knowledge.manual import CoreManual
from prometheus.knowledge.knowledge_base import KnowledgeBase
from prometheus.knowledge.memory import GenerationalMemory


class TestLifeLog:
    """Tests for LifeLog schema."""

    def test_create_life_log(self):
        """Test basic life log creation."""
        log = LifeLog(
            generation=1,
            practitioner_model="test-model",
            practitioner_provider="anthropic",
            start_time=datetime.now().isoformat(),
        )
        assert log.generation == 1
        assert log.practitioner_model == "test-model"
        assert len(log.steps) == 0

    def test_add_step(self):
        """Test adding steps to life log."""
        log = LifeLog(
            generation=1,
            practitioner_model="test",
            practitioner_provider="test",
            start_time=datetime.now().isoformat(),
        )
        step = LifeLogStep(
            step_number=1,
            observation="You see a dusty laboratory",
            thought="I should look around",
            plan="Explore the lab",
            decision="Look",
            action="look",
            result_observation="The lab is dusty",
            reward=0.0,
            cumulative_reward=0.0,
        )
        log.add_step(step)
        assert len(log.steps) == 1
        assert log.steps[0].action == "look"

    def test_total_reward_tracking(self):
        """Test total reward tracking."""
        log = LifeLog(
            generation=1,
            practitioner_model="test",
            practitioner_provider="test",
            start_time=datetime.now().isoformat(),
        )
        step1 = LifeLogStep(1, "o1", "t1", "p1", "d1", "a1", "r1", 0.5, 0.5)
        step2 = LifeLogStep(2, "o2", "t2", "p2", "d2", "a2", "r2", 0.3, 0.8)
        step3 = LifeLogStep(3, "o3", "t3", "p3", "d3", "a3", "r3", -0.1, 0.7)

        log.add_step(step1)
        log.add_step(step2)
        log.add_step(step3)

        assert log.total_reward == pytest.approx(0.7)
        assert log.total_steps == 3

    def test_finalize(self):
        """Test life log finalization."""
        log = LifeLog(
            generation=1,
            practitioner_model="test",
            practitioner_provider="test",
            start_time=datetime.now().isoformat(),
        )
        log.finalize(
            outcome="death",
            final_thoughts="I should have been more careful",
            death_cause="explosion",
        )

        assert log.outcome == "death"
        assert log.final_thoughts == "I should have been more careful"
        assert log.death_cause == "explosion"
        assert log.end_time is not None

    def test_to_dict_and_back(self):
        """Test serialization roundtrip."""
        log = LifeLog(
            generation=1,
            practitioner_model="test",
            practitioner_provider="test",
            start_time=datetime.now().isoformat(),
        )
        step = LifeLogStep(1, "obs", "thought", "plan", "dec", "act", "res", 0.5, 0.5)
        log.add_step(step)
        log.finalize(outcome="success", final_thoughts="Success!")

        data = log.to_dict()
        restored = LifeLog.from_dict(data)

        assert restored.generation == log.generation
        assert len(restored.steps) == len(log.steps)
        assert restored.total_reward == log.total_reward


class TestRecipe:
    """Tests for Recipe schema."""

    def test_create_recipe(self):
        """Test recipe creation."""
        recipe = Recipe(
            ingredients=["lead", "gold"],
            heat_level="HIGH",
            result="transmuted gold",
            reward=1.0,
            confidence=0.8,
        )
        assert recipe.ingredients == ["lead", "gold"]
        assert recipe.reward == 1.0

    def test_recipe_key(self):
        """Test recipe key generation."""
        recipe = Recipe(
            ingredients=["gold", "lead"],
            heat_level="HIGH",
            result="result",
            reward=1.0,
            confidence=0.8,
        )
        # Key should be sorted ingredients with heat
        assert "gold" in recipe.key
        assert "lead" in recipe.key
        assert "HIGH" in recipe.key

    def test_recipe_with_heat(self):
        """Test recipe with heat level."""
        recipe = Recipe(
            ingredients=["lead", "gold"],
            heat_level="HIGH",
            result="transmuted gold",
            reward=1.0,
            confidence=0.8,
        )
        assert recipe.heat_level == "HIGH"

    def test_recipe_no_heat(self):
        """Test recipe without heat level."""
        recipe = Recipe(
            ingredients=["a", "b"],
            heat_level=None,
            result="result",
            reward=0.5,
            confidence=0.5,
        )
        assert "ANY" in recipe.key


class TestCoreManual:
    """Tests for CoreManual."""

    @pytest.fixture
    def temp_dir(self):
        """Create temporary directory for tests."""
        path = tempfile.mkdtemp()
        yield path
        shutil.rmtree(path)

    def test_create_manual(self, temp_dir):
        """Test manual creation."""
        manual = CoreManual(base_path=temp_dir)
        # Load will create initial if none exists
        content = manual.load()
        assert content is not None
        assert len(content) > 0

    def test_word_count(self, temp_dir):
        """Test word count."""
        manual = CoreManual(base_path=temp_dir)
        manual.load()  # Creates initial
        assert manual.word_count > 0
        assert manual.word_count <= CoreManual.MAX_WORDS

    def test_save_and_load(self, temp_dir):
        """Test save and load."""
        manual = CoreManual(base_path=temp_dir)
        test_content = "This is test content for the manual."
        manual._content = test_content
        version = manual.save()

        # Load it back
        manual2 = CoreManual(base_path=temp_dir)
        loaded_content = manual2.load(version)
        assert loaded_content == test_content

    def test_version_tracking(self, temp_dir):
        """Test version tracking."""
        manual = CoreManual(base_path=temp_dir)
        manual.load()  # Creates initial
        initial_version = manual.version

        # Update to next version
        manual.update("New content version", "Updated content")
        assert manual.version == initial_version + 1

    def test_max_word_limit(self, temp_dir):
        """Test that save rejects content over word limit."""
        manual = CoreManual(base_path=temp_dir)
        long_content = " ".join(["word"] * (CoreManual.MAX_WORDS + 100))
        manual._content = long_content

        with pytest.raises(ValueError) as excinfo:
            manual.save()
        assert "exceeds" in str(excinfo.value).lower()

    def test_get_latest_version(self, temp_dir):
        """Test getting latest version."""
        manual = CoreManual(base_path=temp_dir)
        assert manual.get_latest_version() == 0  # No manuals yet

        manual.load()  # Creates initial manual
        assert manual.get_latest_version() >= 1  # At least version 1


class TestKnowledgeBase:
    """Tests for KnowledgeBase."""

    @pytest.fixture
    def temp_kb(self, tmp_path):
        """Create temporary KB for tests."""
        kb_path = tmp_path / "test_kb.json"
        return KnowledgeBase(path=str(kb_path))

    def test_create_kb(self, temp_kb):
        """Test KB creation."""
        assert len(temp_kb.recipes) == 0
        assert len(temp_kb.dangers) == 0

    def test_add_recipe(self, temp_kb):
        """Test adding recipes."""
        recipe = Recipe(
            ingredients=["lead", "gold"],
            heat_level="HIGH",
            result="transmuted gold",
            reward=1.0,
            confidence=0.9,
        )
        temp_kb.add_recipe(recipe)
        assert len(temp_kb.recipes) == 1

    def test_add_danger(self, temp_kb):
        """Test adding dangers."""
        danger = Danger(
            ingredients=["sulfur", "mercury"],
            heat_level="HIGH",
            result="explosion",
            reward=-1.0,
            fatal=True,
            confidence=0.9,
        )
        temp_kb.add_danger(danger)
        assert len(temp_kb.dangers) == 1

    def test_add_hypothesis(self, temp_kb):
        """Test adding hypotheses."""
        hypothesis = Hypothesis(
            ingredients=["salt", "copper"],
            heat_level="LOW",
            expected_outcome="positive",
            reasoning="The colors suggest affinity",
            proposed_generation=1,
        )
        temp_kb.add_hypothesis(hypothesis)
        assert len(temp_kb.hypotheses) == 1

    def test_get_recipe(self, temp_kb):
        """Test recipe lookup."""
        recipe = Recipe(
            ingredients=["lead", "gold"],
            heat_level="HIGH",
            result="transmuted gold",
            reward=1.0,
            confidence=0.9,
        )
        temp_kb.add_recipe(recipe)

        retrieved = temp_kb.get_recipe(recipe.key)
        assert retrieved is not None
        assert retrieved.result == "transmuted gold"

    def test_get_high_confidence_recipes(self, temp_kb):
        """Test getting high confidence recipes."""
        high_conf = Recipe(
            ingredients=["a", "b"],
            heat_level="HIGH",
            result="good",
            reward=1.0,
            confidence=0.95,
        )
        low_conf = Recipe(
            ingredients=["c", "d"],
            heat_level="LOW",
            result="maybe",
            reward=0.5,
            confidence=0.3,
        )
        temp_kb.add_recipe(high_conf)
        temp_kb.add_recipe(low_conf)

        high_recipes = temp_kb.get_high_confidence_recipes(min_confidence=0.8)
        assert len(high_recipes) == 1
        assert high_recipes[0].confidence >= 0.8

    def test_get_fatal_dangers(self, temp_kb):
        """Test getting fatal dangers."""
        fatal = Danger(
            ingredients=["x", "y"],
            heat_level="HIGH",
            result="death",
            reward=-1.0,
            fatal=True,
            confidence=1.0,
        )
        non_fatal = Danger(
            ingredients=["p", "q"],
            heat_level="LOW",
            result="injury",
            reward=-0.3,
            fatal=False,
            confidence=0.8,
        )
        temp_kb.add_danger(fatal)
        temp_kb.add_danger(non_fatal)

        fatals = temp_kb.get_fatal_dangers()
        assert len(fatals) == 1
        assert fatals[0].fatal is True


class TestGenerationalMemory:
    """Tests for GenerationalMemory."""

    @pytest.fixture
    def temp_memory(self, tmp_path):
        """Create temporary memory store for tests."""
        return GenerationalMemory(str(tmp_path / "generations"))

    def test_create_memory(self, temp_memory):
        """Test memory creation."""
        assert temp_memory.base_path.exists()

    def test_save_and_load_life_log(self, temp_memory):
        """Test saving and loading life log."""
        log = LifeLog(
            generation=1,
            practitioner_model="test",
            practitioner_provider="test",
            start_time=datetime.now().isoformat(),
        )
        log.finalize(outcome="success")

        temp_memory.save_life_log(1, log)
        loaded = temp_memory.load_life_log(1)

        assert loaded is not None
        assert loaded.generation == 1
        assert loaded.outcome == "success"

    def test_get_all_generations(self, temp_memory):
        """Test getting all generations."""
        # Create some generations
        for i in range(1, 4):
            log = LifeLog(
                generation=i,
                practitioner_model="test",
                practitioner_provider="test",
                start_time=datetime.now().isoformat(),
            )
            temp_memory.save_life_log(i, log)

        all_gens = temp_memory.get_all_generations()
        assert len(all_gens) == 3
        assert all_gens == [1, 2, 3]

    def test_get_latest_generation(self, temp_memory):
        """Test getting latest generation."""
        assert temp_memory.get_latest_generation() == 0  # Empty

        for i in range(1, 3):
            log = LifeLog(
                generation=i,
                practitioner_model="test",
                practitioner_provider="test",
                start_time=datetime.now().isoformat(),
            )
            temp_memory.save_life_log(i, log)

        assert temp_memory.get_latest_generation() == 2

    def test_empty_memory(self, tmp_path):
        """Test behavior with empty memory."""
        # Use a fresh path that hasn't been touched
        fresh_memory = GenerationalMemory(str(tmp_path / "fresh_generations"))
        # On fresh memory, no generations exist
        assert fresh_memory.get_all_generations() == []
        assert fresh_memory.get_latest_generation() == 0

    def test_get_recent_memories(self, temp_memory):
        """Test getting recent memories."""
        for i in range(1, 6):
            log = LifeLog(
                generation=i,
                practitioner_model="test",
                practitioner_provider="test",
                start_time=datetime.now().isoformat(),
            )
            log.finalize(outcome="success" if i % 2 == 0 else "death")
            temp_memory.save_life_log(i, log)

        recent = temp_memory.get_recent_memories(n=3)
        assert len(recent) == 3
        # Should be most recent first (5, 4, 3)
        assert recent[0]["generation_id"] == 5
        assert recent[1]["generation_id"] == 4
        assert recent[2]["generation_id"] == 3
