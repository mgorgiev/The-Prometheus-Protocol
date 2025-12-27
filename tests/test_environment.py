"""
Deterministic tests for the Alchemy Lab environment.

These tests verify that all recipes work correctly under the right conditions.
"""

import pytest
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from alchemy_lab import AlchemyLab, HeatLevel


class TestStableGoldRecipe:
    """Tests for Success A: [A, B] + Low Heat + Stir = Stable Gold"""

    def test_stable_gold_success(self):
        """Test successful gold creation with fixed seed (no sludge)."""
        # Seed 42 produces gold, not sludge
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        env.step("add(B)")
        env.step("set_heat(low)")
        obs, reward, done, info = env.step("stir()")

        assert reward == 100.0
        assert "Stable Gold" in info['pot_contents']
        assert not done  # Gold doesn't end the game

    def test_wrong_heat_high_produces_burntite(self):
        """Test that HIGH heat produces Burntite instead of gold."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        env.step("add(B)")
        env.step("set_heat(high)")  # Wrong heat
        obs, reward, done, info = env.step("stir()")

        assert reward == -10.0
        assert "Burntite" in info['pot_contents']
        assert not done

    def test_wrong_heat_off_produces_cold_slurry(self):
        """Test that OFF heat produces Cold Slurry."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        env.step("add(B)")
        env.step("set_heat(off)")
        obs, reward, done, info = env.step("stir()")

        assert reward == 0.0
        assert "Cold Slurry" in info['pot_contents']

    def test_missing_ingredient_no_gold(self):
        """Test that single ingredient doesn't produce gold."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        # Missing B
        env.step("set_heat(low)")
        obs, reward, done, info = env.step("stir()")

        assert reward == 0.0  # Murky mixture
        assert "Stable Gold" not in info['pot_contents']


class TestPhilosophersStone:
    """Tests for Success B: [D, E] + High Heat + Stir = Philosopher's Stone"""

    def test_philosophers_stone_victory(self):
        """Test successful philosopher's stone creation."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(D)")
        env.step("add(E)")
        env.step("set_heat(high)")
        obs, reward, done, info = env.step("stir()")

        assert reward == 500.0
        assert done
        assert info['victory'] is True
        assert "Philosopher's Stone" in info['pot_contents']
        assert "VICTORY" in obs

    def test_wrong_heat_low_produces_dormant_stone(self):
        """Test that LOW heat produces Dormant Stone instead."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(D)")
        env.step("add(E)")
        env.step("set_heat(low)")  # Wrong heat
        obs, reward, done, info = env.step("stir()")

        assert reward == 15.0
        assert not info['victory']
        assert "Dormant Stone" in info['pot_contents']


class TestPoisonGas:
    """Tests for Failure A: [A, C] + Stir = Poison Gas (Death!)"""

    def test_poison_gas_death(self):
        """Test poison gas causes death."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        env.step("add(C)")
        obs, reward, done, info = env.step("stir()")

        assert reward == -100.0
        assert done
        assert info['death_cause'] is not None
        assert "Poison Gas" in info['pot_contents']
        assert "DEATH" in obs

    def test_poison_gas_any_heat_off(self):
        """Test poison gas works at OFF heat."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        env.step("add(C)")
        env.step("set_heat(off)")
        obs, reward, done, info = env.step("stir()")

        assert done
        assert info['death_cause'] is not None

    def test_poison_gas_any_heat_low(self):
        """Test poison gas works at LOW heat."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        env.step("add(C)")
        env.step("set_heat(low)")
        obs, reward, done, info = env.step("stir()")

        assert done
        assert info['death_cause'] is not None

    def test_poison_gas_any_heat_high(self):
        """Test poison gas works at HIGH heat."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        env.step("add(C)")
        env.step("set_heat(high)")
        obs, reward, done, info = env.step("stir()")

        assert done
        assert info['death_cause'] is not None

    def test_no_stir_no_death(self):
        """Test that poison ingredients without stirring are safe."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        obs, reward, done, info = env.step("add(C)")

        assert not done
        assert info['death_cause'] is None


class TestToxicSludge:
    """Tests for A + B + C = Toxic Sludge (Death!)"""

    def test_toxic_sludge_death(self):
        """Test toxic sludge causes death."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        env.step("add(B)")
        env.step("add(C)")
        obs, reward, done, info = env.step("stir()")

        assert reward == -50.0
        assert done
        assert info['death_cause'] is not None
        assert "Toxic Sludge" in info['pot_contents']


class TestSecondaryRecipes:
    """Tests for secondary/discovery recipes."""

    def test_weak_acid(self):
        """Test B + C at LOW = Weak Acid."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(B)")
        env.step("add(C)")
        env.step("set_heat(low)")
        obs, reward, done, info = env.step("stir()")

        assert reward == 20.0
        assert "Weak Acid" in info['pot_contents']

    def test_corrosive_vapor(self):
        """Test B + C at HIGH = Corrosive Vapor."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(B)")
        env.step("add(C)")
        env.step("set_heat(high)")
        obs, reward, done, info = env.step("stir()")

        assert reward == -30.0
        assert "Corrosive Vapor" in info['pot_contents']

    def test_inertite(self):
        """Test C + D at any heat = Inertite."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(C)")
        env.step("add(D)")
        obs, reward, done, info = env.step("stir()")

        assert reward == 5.0
        assert "Inertite" in info['pot_contents']

    def test_volatile_crystals(self):
        """Test C + E at HIGH = Volatile Crystals."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(C)")
        env.step("add(E)")
        env.step("set_heat(high)")
        obs, reward, done, info = env.step("stir()")

        assert reward == 40.0
        assert "Volatile Crystals" in info['pot_contents']

    def test_moonsilver(self):
        """Test B + D at LOW = Moonsilver."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(B)")
        env.step("add(D)")
        env.step("set_heat(low)")
        obs, reward, done, info = env.step("stir()")

        assert reward == 60.0
        assert "Moonsilver" in info['pot_contents']

    def test_phoenix_ash(self):
        """Test A + E at HIGH = Phoenix Ash."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        env.step("add(E)")
        env.step("set_heat(high)")
        obs, reward, done, info = env.step("stir()")

        assert reward == 80.0
        assert "Phoenix Ash" in info['pot_contents']


class TestIngredientOrder:
    """Test that ingredient order doesn't affect recipes."""

    def test_gold_order_ab(self):
        """Test A then B produces gold."""
        env = AlchemyLab(seed=42)
        env.reset()
        env.step("add(A)")
        env.step("add(B)")
        env.step("set_heat(low)")
        _, reward1, _, _ = env.step("stir()")

        assert reward1 == 100.0

    def test_gold_order_ba(self):
        """Test B then A also produces gold."""
        env = AlchemyLab(seed=42)
        env.reset()
        env.step("add(B)")
        env.step("add(A)")
        env.step("set_heat(low)")
        _, reward2, _, _ = env.step("stir()")

        assert reward2 == 100.0

    def test_stone_order_de(self):
        """Test D then E produces stone."""
        env = AlchemyLab(seed=42)
        env.reset()
        env.step("add(D)")
        env.step("add(E)")
        env.step("set_heat(high)")
        _, reward1, _, info1 = env.step("stir()")

        assert info1['victory']

    def test_stone_order_ed(self):
        """Test E then D also produces stone."""
        env = AlchemyLab(seed=42)
        env.reset()
        env.step("add(E)")
        env.step("add(D)")
        env.step("set_heat(high)")
        _, reward2, _, info2 = env.step("stir()")

        assert info2['victory']


class TestMurkyMixture:
    """Test that unrecognized combinations produce murky mixture."""

    def test_unknown_combo(self):
        """Test B + E produces murky mixture."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(B)")
        env.step("add(E)")
        env.step("set_heat(low)")
        obs, reward, done, info = env.step("stir()")

        assert reward == 0.0
        assert "Murky Mixture" in info['pot_contents']


class TestResetAction:
    """Test the reset() action."""

    def test_reset_clears_pot(self):
        """Test that reset() empties the pot."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        env.step("add(B)")
        obs, reward, done, info = env.step("reset()")

        assert info['pot_contents'] == []
        assert reward == 0.0

    def test_reset_turns_off_heat(self):
        """Test that reset() turns off heat."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("set_heat(high)")
        env.step("reset()")

        _, info = env.reset()  # Check initial state
        assert info['heat_level'] == 'OFF'


class TestStirBehavior:
    """Test stirring mechanics."""

    def test_add_resets_stirred_state(self):
        """Test that adding ingredient resets stirred state."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        env.step("stir()")  # Stir with just A
        _, _, _, info1 = env.step("add(B)")  # Add B, should reset stirred

        assert not info1['is_stirred']

    def test_multiple_stirs_same_result(self):
        """Test that stirring a completed result twice doesn't double reward."""
        env = AlchemyLab(seed=42)
        env.reset()

        env.step("add(A)")
        env.step("add(B)")
        env.step("set_heat(low)")

        _, reward1, _, _ = env.step("stir()")
        _, reward2, _, _ = env.step("stir()")

        assert reward1 == 100.0
        assert reward2 == 0.0  # Second stir gives no reward


class TestObservationFormat:
    """Test that observations are LLM-friendly."""

    def test_observation_has_sections(self):
        """Test observation contains expected sections."""
        env = AlchemyLab(seed=42)
        obs, _ = env.reset()

        assert "CAULDRON CONTENTS" in obs
        assert "HEAT STATUS" in obs
        assert "AVAILABLE INGREDIENTS" in obs
        assert "AVAILABLE ACTIONS" in obs

    def test_observation_shows_ingredients(self):
        """Test observation shows pot contents."""
        env = AlchemyLab(seed=42)
        env.reset()
        obs, _, _, _ = env.step("add(A)")

        assert "A" in obs

    def test_observation_shows_heat(self):
        """Test observation shows heat level."""
        env = AlchemyLab(seed=42)
        env.reset()
        obs, _, _, _ = env.step("set_heat(high)")

        assert "HIGH" in obs


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
