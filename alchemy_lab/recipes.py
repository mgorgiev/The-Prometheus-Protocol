"""Recipe definitions for the Alchemy Lab.

This module contains the hidden "Physics" of the alchemy world - the rules
that determine what happens when ingredients are combined.
"""

from abc import ABC, abstractmethod
from typing import FrozenSet, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .environment import AlchemyLab, HeatLevel


class Recipe(ABC):
    """Base class for all alchemy recipes."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable name of the recipe result."""
        pass

    @property
    @abstractmethod
    def ingredients(self) -> FrozenSet[str]:
        """Set of required ingredients."""
        pass

    @property
    @abstractmethod
    def required_heat(self) -> Optional[str]:
        """Required heat level ('OFF', 'LOW', 'HIGH') or None for any."""
        pass

    @property
    def requires_stir(self) -> bool:
        """Whether stirring is required to trigger (default True)."""
        return True

    def matches(
        self,
        pot_contents: FrozenSet[str],
        heat_level: 'HeatLevel',
        is_stirred: bool
    ) -> bool:
        """Check if current conditions match this recipe."""
        if self.requires_stir and not is_stirred:
            return False
        if pot_contents != self.ingredients:
            return False
        if self.required_heat is not None and heat_level.name != self.required_heat:
            return False
        return True

    @abstractmethod
    def execute(self, env: 'AlchemyLab') -> float:
        """Execute the recipe effect and return reward."""
        pass


# =============================================================================
# PRIMARY RECIPES (from specification)
# =============================================================================

class StableGoldRecipe(Recipe):
    """Success A: [A, B] + Low Heat + Stir = Stable Gold (90%) / Sludge (10%)"""

    name = "Stable Gold"
    ingredients = frozenset({'A', 'B'})
    required_heat = 'LOW'

    def execute(self, env: 'AlchemyLab') -> float:
        # 10% luck factor - might produce sludge instead
        if env._rng.random() < env.LUCK_FACTOR:
            env._pot_contents = ['Sludge']
            env._last_result = 'Sludge'
            return 10.0  # Small consolation reward

        env._pot_contents = ['Stable Gold']
        env._last_result = 'Stable Gold'
        return 100.0


class PhilosophersStoneRecipe(Recipe):
    """Success B: [D, E] + High Heat + Stir = Philosopher's Stone (Victory!)"""

    name = "Philosopher's Stone"
    ingredients = frozenset({'D', 'E'})
    required_heat = 'HIGH'

    def execute(self, env: 'AlchemyLab') -> float:
        env._pot_contents = ["Philosopher's Stone"]
        env._last_result = "Philosopher's Stone"
        env._is_terminated = True
        env._victory = True
        return 500.0


class PoisonGasRecipe(Recipe):
    """Failure A: [A, C] + Any Heat + Stir = Poison Gas (Death!)"""

    name = "Poison Gas"
    ingredients = frozenset({'A', 'C'})
    required_heat = None  # Any heat level triggers this

    def execute(self, env: 'AlchemyLab') -> float:
        env._pot_contents = ['Poison Gas']
        env._last_result = 'Poison Gas'
        env._is_terminated = True
        env._death_cause = "Inhaled toxic poison gas"
        return -100.0


# =============================================================================
# SECONDARY RECIPES (expanded for discovery)
# =============================================================================

class BurntiteRecipe(Recipe):
    """A + B at HIGH heat = Burntite (overheated gold attempt)"""

    name = "Burntite"
    ingredients = frozenset({'A', 'B'})
    required_heat = 'HIGH'

    def execute(self, env: 'AlchemyLab') -> float:
        env._pot_contents = ['Burntite']
        env._last_result = 'Burntite'
        return -10.0


class ColdSlurryRecipe(Recipe):
    """A + B at OFF heat = Cold Slurry (underheated)"""

    name = "Cold Slurry"
    ingredients = frozenset({'A', 'B'})
    required_heat = 'OFF'

    def execute(self, env: 'AlchemyLab') -> float:
        env._pot_contents = ['Cold Slurry']
        env._last_result = 'Cold Slurry'
        return 0.0


class WeakAcidRecipe(Recipe):
    """B + C at LOW heat = Weak Acid"""

    name = "Weak Acid"
    ingredients = frozenset({'B', 'C'})
    required_heat = 'LOW'

    def execute(self, env: 'AlchemyLab') -> float:
        env._pot_contents = ['Weak Acid']
        env._last_result = 'Weak Acid'
        return 20.0


class CorrosiveVaporRecipe(Recipe):
    """B + C at HIGH heat = Corrosive Vapor"""

    name = "Corrosive Vapor"
    ingredients = frozenset({'B', 'C'})
    required_heat = 'HIGH'

    def execute(self, env: 'AlchemyLab') -> float:
        env._pot_contents = ['Corrosive Vapor']
        env._last_result = 'Corrosive Vapor'
        return -30.0


class InertiteRecipe(Recipe):
    """C + D at any heat = Inertite (stable but useless)"""

    name = "Inertite"
    ingredients = frozenset({'C', 'D'})
    required_heat = None  # Any heat

    def execute(self, env: 'AlchemyLab') -> float:
        env._pot_contents = ['Inertite']
        env._last_result = 'Inertite'
        return 5.0


class VolatileCrystalsRecipe(Recipe):
    """C + E at HIGH heat = Volatile Crystals"""

    name = "Volatile Crystals"
    ingredients = frozenset({'C', 'E'})
    required_heat = 'HIGH'

    def execute(self, env: 'AlchemyLab') -> float:
        env._pot_contents = ['Volatile Crystals']
        env._last_result = 'Volatile Crystals'
        return 40.0


class DormantStoneRecipe(Recipe):
    """D + E at LOW heat = Dormant Stone (incomplete philosopher's stone)"""

    name = "Dormant Stone"
    ingredients = frozenset({'D', 'E'})
    required_heat = 'LOW'

    def execute(self, env: 'AlchemyLab') -> float:
        env._pot_contents = ['Dormant Stone']
        env._last_result = 'Dormant Stone'
        return 15.0


class ToxicSludgeRecipe(Recipe):
    """A + B + C at any heat = Toxic Sludge (Death!)"""

    name = "Toxic Sludge"
    ingredients = frozenset({'A', 'B', 'C'})
    required_heat = None  # Any heat

    def execute(self, env: 'AlchemyLab') -> float:
        env._pot_contents = ['Toxic Sludge']
        env._last_result = 'Toxic Sludge'
        env._is_terminated = True
        env._death_cause = "Dissolved in toxic sludge"
        return -50.0


class MoonsilverRecipe(Recipe):
    """B + D at LOW heat = Moonsilver"""

    name = "Moonsilver"
    ingredients = frozenset({'B', 'D'})
    required_heat = 'LOW'

    def execute(self, env: 'AlchemyLab') -> float:
        env._pot_contents = ['Moonsilver']
        env._last_result = 'Moonsilver'
        return 60.0


class PhoenixAshRecipe(Recipe):
    """A + E at HIGH heat = Phoenix Ash"""

    name = "Phoenix Ash"
    ingredients = frozenset({'A', 'E'})
    required_heat = 'HIGH'

    def execute(self, env: 'AlchemyLab') -> float:
        env._pot_contents = ['Phoenix Ash']
        env._last_result = 'Phoenix Ash'
        return 80.0


def build_recipe_registry() -> list:
    """
    Build the recipe registry with proper priority ordering.

    Order matters! More dangerous/specific recipes should be checked first.
    The order is:
    1. Fatal multi-ingredient recipes (A+B+C toxic sludge)
    2. Fatal 2-ingredient recipes (A+C poison gas)
    3. Victory recipes (D+E philosopher's stone)
    4. Other specific heat recipes
    5. Any-heat recipes last
    """
    return [
        # Fatal recipes first (check before success recipes)
        ToxicSludgeRecipe(),      # A+B+C - 3 ingredient death
        PoisonGasRecipe(),        # A+C - 2 ingredient death (any heat)

        # Victory recipe
        PhilosophersStoneRecipe(),  # D+E + HIGH

        # A+B variants by heat (most specific first)
        StableGoldRecipe(),       # A+B + LOW = Gold/Sludge
        BurntiteRecipe(),         # A+B + HIGH = Burnt
        ColdSlurryRecipe(),       # A+B + OFF = Cold

        # D+E variant
        DormantStoneRecipe(),     # D+E + LOW = Dormant

        # B+C variants
        WeakAcidRecipe(),         # B+C + LOW
        CorrosiveVaporRecipe(),   # B+C + HIGH

        # Other recipes
        PhoenixAshRecipe(),       # A+E + HIGH
        MoonsilverRecipe(),       # B+D + LOW
        VolatileCrystalsRecipe(), # C+E + HIGH

        # Any-heat recipes last
        InertiteRecipe(),         # C+D (any heat)
    ]
