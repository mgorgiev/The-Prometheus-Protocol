"""
Stochastic tests for the Alchemy Lab environment.

These tests verify the 10% luck factor that causes Stable Gold
to sometimes produce Sludge instead.
"""

import pytest
import sys
import os
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from alchemy_lab import AlchemyLab


class TestLuckFactor:
    """Tests for the 10% luck factor on Stable Gold."""

    def test_sludge_probability(self):
        """
        Test that sludge occurs approximately 10% of the time.

        Uses 1000 iterations and checks that sludge rate is within
        reasonable statistical bounds (5-15%).
        """
        iterations = 1000
        results = Counter()

        for seed in range(iterations):
            env = AlchemyLab(seed=seed)
            env.reset()

            env.step("add(A)")
            env.step("add(B)")
            env.step("set_heat(low)")
            _, reward, _, info = env.step("stir()")

            if "Sludge" in info['pot_contents']:
                results['sludge'] += 1
            elif "Stable Gold" in info['pot_contents']:
                results['gold'] += 1
            else:
                results['other'] += 1

        sludge_rate = results['sludge'] / iterations
        gold_rate = results['gold'] / iterations

        # Expected: 10% sludge with reasonable tolerance
        # For p=0.1, n=1000: std = sqrt(0.1 * 0.9 / 1000) ≈ 0.0095
        # 99% CI: 0.1 +/- 2.58 * 0.0095 ≈ [0.075, 0.125]
        # Using wider bounds to avoid flaky tests
        assert 0.05 <= sludge_rate <= 0.15, \
            f"Sludge rate {sludge_rate:.3f} outside expected range [0.05, 0.15]"

        assert 0.85 <= gold_rate <= 0.95, \
            f"Gold rate {gold_rate:.3f} outside expected range [0.85, 0.95]"

        assert results['other'] == 0, \
            f"Unexpected results: {results['other']} non-gold/sludge outcomes"

    def test_deterministic_with_same_seed(self):
        """Test that the same seed produces the same result every time."""
        test_seed = 12345
        results = []

        for _ in range(10):
            env = AlchemyLab(seed=test_seed)
            env.reset()

            env.step("add(A)")
            env.step("add(B)")
            env.step("set_heat(low)")
            _, _, _, info = env.step("stir()")

            results.append(tuple(info['pot_contents']))

        # All results should be identical
        assert len(set(results)) == 1, \
            f"Same seed produced different results: {set(results)}"

    def test_different_seeds_produce_variation(self):
        """Test that different seeds can produce different results."""
        result_by_seed = {}

        for seed in range(100):
            env = AlchemyLab(seed=seed)
            env.reset()

            env.step("add(A)")
            env.step("add(B)")
            env.step("set_heat(low)")
            _, _, _, info = env.step("stir()")

            result = tuple(info['pot_contents'])
            result_by_seed[seed] = result

        unique_results = set(result_by_seed.values())

        # Should have both gold and sludge in results
        assert len(unique_results) >= 2, \
            f"Expected variation across seeds, got only: {unique_results}"

    def test_reset_preserves_rng_state(self):
        """Test that reset() with no seed continues the RNG sequence."""
        env = AlchemyLab(seed=42)

        # First run
        env.reset()
        env.step("add(A)")
        env.step("add(B)")
        env.step("set_heat(low)")
        _, _, _, info1 = env.step("stir()")
        result1 = info1['pot_contents'][0]

        # Reset without seed and run again
        env.reset()
        env.step("add(A)")
        env.step("add(B)")
        env.step("set_heat(low)")
        _, _, _, info2 = env.step("stir()")
        result2 = info2['pot_contents'][0]

        # Results may or may not be the same (depends on RNG state)
        # This just tests that the code runs without error
        assert result1 in ['Stable Gold', 'Sludge']
        assert result2 in ['Stable Gold', 'Sludge']

    def test_reset_with_new_seed(self):
        """Test that reset(seed=X) reseeds the RNG."""
        env = AlchemyLab(seed=42)

        # First run
        env.reset()
        env.step("add(A)")
        env.step("add(B)")
        env.step("set_heat(low)")
        _, _, _, info1 = env.step("stir()")

        # Reset with same seed
        env.reset(seed=42)
        env.step("add(A)")
        env.step("add(B)")
        env.step("set_heat(low)")
        _, _, _, info2 = env.step("stir()")

        # Should get the same result
        assert info1['pot_contents'] == info2['pot_contents']

    def test_find_sludge_seed(self):
        """Find and verify a seed that produces sludge."""
        sludge_seed = None

        for seed in range(100):
            env = AlchemyLab(seed=seed)
            env.reset()

            env.step("add(A)")
            env.step("add(B)")
            env.step("set_heat(low)")
            _, reward, _, info = env.step("stir()")

            if "Sludge" in info['pot_contents']:
                sludge_seed = seed
                break

        assert sludge_seed is not None, "Could not find a seed that produces sludge"

        # Verify the sludge seed works consistently
        for _ in range(5):
            env = AlchemyLab(seed=sludge_seed)
            env.reset()

            env.step("add(A)")
            env.step("add(B)")
            env.step("set_heat(low)")
            _, reward, _, info = env.step("stir()")

            assert "Sludge" in info['pot_contents'], \
                f"Seed {sludge_seed} should always produce Sludge"
            assert reward == 10.0, \
                f"Sludge should give reward 10, got {reward}"

    def test_find_gold_seed(self):
        """Find and verify a seed that produces gold."""
        gold_seed = None

        for seed in range(100):
            env = AlchemyLab(seed=seed)
            env.reset()

            env.step("add(A)")
            env.step("add(B)")
            env.step("set_heat(low)")
            _, reward, _, info = env.step("stir()")

            if "Stable Gold" in info['pot_contents']:
                gold_seed = seed
                break

        assert gold_seed is not None, "Could not find a seed that produces gold"

        # Verify the gold seed works consistently
        for _ in range(5):
            env = AlchemyLab(seed=gold_seed)
            env.reset()

            env.step("add(A)")
            env.step("add(B)")
            env.step("set_heat(low)")
            _, reward, _, info = env.step("stir()")

            assert "Stable Gold" in info['pot_contents'], \
                f"Seed {gold_seed} should always produce Stable Gold"
            assert reward == 100.0, \
                f"Gold should give reward 100, got {reward}"


class TestOtherRecipesNotStochastic:
    """Verify that other recipes are deterministic (no luck factor)."""

    def test_philosophers_stone_always_succeeds(self):
        """Philosopher's Stone should never fail due to luck."""
        for seed in range(50):
            env = AlchemyLab(seed=seed)
            env.reset()

            env.step("add(D)")
            env.step("add(E)")
            env.step("set_heat(high)")
            _, reward, done, info = env.step("stir()")

            assert "Philosopher's Stone" in info['pot_contents'], \
                f"Seed {seed} failed to produce Philosopher's Stone"
            assert reward == 500.0
            assert info['victory']

    def test_poison_gas_always_kills(self):
        """Poison Gas should always kill."""
        for seed in range(50):
            env = AlchemyLab(seed=seed)
            env.reset()

            env.step("add(A)")
            env.step("add(C)")
            _, reward, done, info = env.step("stir()")

            assert "Poison Gas" in info['pot_contents'], \
                f"Seed {seed} failed to produce Poison Gas"
            assert reward == -100.0
            assert info['death_cause'] is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
