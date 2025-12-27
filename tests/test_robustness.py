"""
Robustness tests for the Alchemy Lab environment.

These tests verify that the environment handles invalid inputs gracefully
without crashing, returning appropriate error messages instead.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from alchemy_lab import AlchemyLab


class TestMalformedActions:
    """Tests for malformed action strings."""

    @pytest.fixture
    def env(self):
        """Fresh environment for each test."""
        lab = AlchemyLab(seed=42)
        lab.reset()
        return lab

    def test_missing_parentheses(self, env):
        """Test action without parentheses."""
        obs, reward, done, info = env.step("add A")

        assert reward == -1.0
        assert info['last_error'] is not None
        assert not done  # Should not crash or end game

    def test_empty_action(self, env):
        """Test empty string action."""
        obs, reward, done, info = env.step("")

        assert reward == -1.0
        assert info['last_error'] is not None

    def test_whitespace_only(self, env):
        """Test whitespace-only action."""
        obs, reward, done, info = env.step("   ")

        assert reward == -1.0
        assert info['last_error'] is not None

    def test_unknown_action(self, env):
        """Test unknown action name."""
        obs, reward, done, info = env.step("explode()")

        assert reward == -1.0
        assert "Unknown action" in info['last_error']

    def test_typo_in_action(self, env):
        """Test common typos in actions."""
        obs, reward, done, info = env.step("ad(A)")  # Missing 'd'

        assert reward == -1.0
        assert info['last_error'] is not None

    def test_extra_parentheses(self, env):
        """Test extra parentheses."""
        obs, reward, done, info = env.step("add((A))")

        assert reward == -1.0

    def test_sql_injection_attempt(self, env):
        """Test SQL injection-like input doesn't crash."""
        obs, reward, done, info = env.step("add('; DROP TABLE users; --)")

        assert reward == -1.0
        assert not done  # Should not crash

    def test_very_long_action(self, env):
        """Test extremely long action string."""
        long_action = "add(" + "A" * 10000 + ")"
        obs, reward, done, info = env.step(long_action)

        assert reward == -1.0
        assert not done

    def test_unicode_action(self, env):
        """Test unicode characters in action."""
        obs, reward, done, info = env.step("add(🔥)")

        assert reward == -1.0
        assert not done

    def test_newline_in_action(self, env):
        """Test newline character in action."""
        obs, reward, done, info = env.step("add(\nA)")

        # Might parse A or might fail - either way shouldn't crash
        assert not done or info['death_cause'] is None


class TestInvalidIngredients:
    """Tests for invalid ingredient handling."""

    @pytest.fixture
    def env(self):
        lab = AlchemyLab(seed=42)
        lab.reset()
        return lab

    def test_unknown_ingredient_z(self, env):
        """Test adding unknown ingredient Z."""
        obs, reward, done, info = env.step("add(Z)")

        assert reward == -1.0
        assert "Unknown ingredient" in info['last_error']

    def test_unknown_ingredient_gravel(self, env):
        """Test adding 'Gravel' (from spec example)."""
        obs, reward, done, info = env.step("add(Gravel)")

        assert reward == -1.0
        assert "Unknown ingredient" in info['last_error']

    def test_numeric_ingredient(self, env):
        """Test adding numeric ingredient."""
        obs, reward, done, info = env.step("add(123)")

        assert reward == -1.0

    def test_empty_ingredient(self, env):
        """Test adding empty ingredient."""
        obs, reward, done, info = env.step("add()")

        assert reward == -1.0

    def test_multiple_ingredients_at_once(self, env):
        """Test adding multiple ingredients in one call."""
        obs, reward, done, info = env.step("add(A, B)")

        assert reward == -1.0
        assert "exactly one" in info['last_error'].lower()

    def test_duplicate_ingredient(self, env):
        """Test adding same ingredient twice."""
        env.step("add(A)")
        obs, reward, done, info = env.step("add(A)")

        assert reward == -1.0
        assert "already" in info['last_error'].lower() or "not available" in info['last_error'].lower()

    def test_lowercase_ingredient_accepted(self, env):
        """Test that lowercase ingredients are accepted."""
        obs, reward, done, info = env.step("add(a)")

        assert reward == 0.0  # Should work
        assert "A" in info['pot_contents']


class TestInvalidHeatLevels:
    """Tests for invalid heat level handling."""

    @pytest.fixture
    def env(self):
        lab = AlchemyLab(seed=42)
        lab.reset()
        return lab

    def test_unknown_heat_level(self, env):
        """Test unknown heat level 'extreme'."""
        obs, reward, done, info = env.step("set_heat(extreme)")

        assert reward == -1.0
        assert "Invalid heat level" in info['last_error']

    def test_medium_heat_not_valid(self, env):
        """Test that 'medium' heat is not valid."""
        obs, reward, done, info = env.step("set_heat(medium)")

        assert reward == -1.0
        assert "Invalid heat level" in info['last_error']

    def test_numeric_heat_level(self, env):
        """Test numeric heat level."""
        obs, reward, done, info = env.step("set_heat(100)")

        assert reward == -1.0

    def test_empty_heat_level(self, env):
        """Test empty heat level."""
        obs, reward, done, info = env.step("set_heat()")

        assert reward == -1.0

    def test_multiple_heat_levels(self, env):
        """Test multiple heat levels at once."""
        obs, reward, done, info = env.step("set_heat(low, high)")

        assert reward == -1.0


class TestEdgeCases:
    """Tests for edge cases in environment behavior."""

    @pytest.fixture
    def env(self):
        lab = AlchemyLab(seed=42)
        lab.reset()
        return lab

    def test_stir_empty_pot(self, env):
        """Test stirring empty pot."""
        obs, reward, done, info = env.step("stir()")

        assert reward == -1.0
        assert "empty" in info['last_error'].lower()

    def test_action_after_death(self, env):
        """Test that actions after death are ignored."""
        # Cause death
        env.step("add(A)")
        env.step("add(C)")
        env.step("stir()")

        # Try to act after death
        obs, reward, done, info = env.step("add(B)")

        assert done
        assert reward == 0.0  # No reward change after death

    def test_action_after_victory(self, env):
        """Test that actions after victory are ignored."""
        # Win
        env.step("add(D)")
        env.step("add(E)")
        env.step("set_heat(high)")
        env.step("stir()")

        # Try to act after victory
        obs, reward, done, info = env.step("add(A)")

        assert done
        assert info['victory']
        assert reward == 0.0


class TestMaxStepsTruncation:
    """Tests for max steps truncation."""

    def test_truncation_at_max_steps(self):
        """Test that environment truncates at max steps."""
        env = AlchemyLab(seed=42)
        env.MAX_STEPS = 10  # Override for testing
        env.reset()

        truncated = False
        for i in range(15):
            obs, reward, done, info = env.step("set_heat(low)")

            if done:
                truncated = info.get('truncated', False)
                break

        assert done
        assert truncated

    def test_step_count_tracked(self):
        """Test that step count is properly tracked."""
        env = AlchemyLab(seed=42)
        env.reset()

        for i in range(5):
            _, _, _, info = env.step("set_heat(low)")
            assert info['step_count'] == i + 1


class TestCaseInsensitivity:
    """Test that actions are case-insensitive."""

    @pytest.fixture
    def env(self):
        lab = AlchemyLab(seed=42)
        lab.reset()
        return lab

    def test_uppercase_action(self, env):
        """Test ADD(A) works."""
        obs, reward, done, info = env.step("ADD(A)")

        assert reward == 0.0
        assert "A" in info['pot_contents']

    def test_mixed_case_action(self, env):
        """Test Add(a) works."""
        obs, reward, done, info = env.step("Add(a)")

        assert reward == 0.0
        assert "A" in info['pot_contents']

    def test_uppercase_heat(self, env):
        """Test SET_HEAT(LOW) works."""
        obs, reward, done, info = env.step("SET_HEAT(LOW)")

        assert reward == 0.0
        assert info['heat_level'] == 'LOW'

    def test_mixed_case_heat(self, env):
        """Test Set_Heat(Low) works."""
        obs, reward, done, info = env.step("Set_Heat(Low)")

        assert reward == 0.0
        assert info['heat_level'] == 'LOW'


class TestGetValidActions:
    """Test the get_valid_actions() helper method."""

    def test_initial_valid_actions(self):
        """Test valid actions at start."""
        env = AlchemyLab(seed=42)
        env.reset()

        actions = env.get_valid_actions()

        assert "add(A)" in actions
        assert "add(B)" in actions
        assert "set_heat(low)" in actions
        assert "stir()" not in actions  # Can't stir empty pot
        assert "reset()" in actions

    def test_valid_actions_with_pot_contents(self):
        """Test valid actions after adding ingredient."""
        env = AlchemyLab(seed=42)
        env.reset()
        env.step("add(A)")

        actions = env.get_valid_actions()

        assert "add(A)" not in actions  # Already in pot
        assert "add(B)" in actions
        assert "stir()" in actions  # Can stir now

    def test_no_valid_actions_after_death(self):
        """Test no valid actions after terminal state."""
        env = AlchemyLab(seed=42)
        env.reset()
        env.step("add(A)")
        env.step("add(C)")
        env.step("stir()")

        actions = env.get_valid_actions()

        assert actions == []


class TestRenderMethod:
    """Test the render() method."""

    def test_render_returns_observation(self):
        """Test that render() returns the current observation."""
        env = AlchemyLab(seed=42)
        env.reset()
        env.step("add(A)")

        rendered = env.render()

        assert "CAULDRON CONTENTS" in rendered
        assert "A" in rendered


class TestTotalRewardTracking:
    """Test that total reward is properly tracked."""

    def test_total_reward_accumulates(self):
        """Test that total reward accumulates correctly."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        env.step("add(B)")
        env.step("set_heat(low)")
        _, reward, _, info = env.step("stir()")

        assert info['total_reward'] == reward  # First recipe reward

    def test_total_reward_includes_penalties(self):
        """Test that penalties are included in total reward."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("invalid_action()")  # -1 penalty
        env.step("add(Z)")  # -1 penalty

        _, _, _, info = env.step("set_heat(low)")

        assert info['total_reward'] == -2.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
