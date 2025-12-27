"""
Alchemy Lab Environment for AI Agent Testing.

A deterministic, text-based state machine that acts as a testing world
for AI agents. The environment manages hidden "Physics" rules and returns
LLM-readable observations.

Example usage:
    >>> from alchemy_lab import AlchemyLab
    >>> env = AlchemyLab(seed=42)
    >>> obs, info = env.reset()
    >>> obs, reward, done, info = env.step("add(A)")
    >>> obs, reward, done, info = env.step("add(B)")
    >>> obs, reward, done, info = env.step("set_heat(low)")
    >>> obs, reward, done, info = env.step("stir()")
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Any, Optional, List, Set, Tuple
import random
import re

from .exceptions import InvalidActionError, InvalidIngredientError, IngredientNotAvailableError
from .observations import format_observation
from .recipes import build_recipe_registry


class HeatLevel(Enum):
    """Temperature settings for the alchemy lab burner."""
    OFF = 0
    LOW = 1
    HIGH = 2


@dataclass
class LabState:
    """Immutable snapshot of the lab state for observation formatting."""
    inventory: Set[str]
    pot_contents: List[str]
    heat_level: HeatLevel
    is_stirred: bool
    step_count: int
    is_terminated: bool
    death_cause: Optional[str] = None
    victory: bool = False


class AlchemyLab:
    """
    Text-based Alchemy Lab environment for AI agent testing.

    This environment simulates an alchemy lab where agents can:
    - Add ingredients to a cauldron
    - Adjust the heat level
    - Stir to trigger reactions
    - Discover recipes through experimentation

    The environment follows a Gymnasium-style interface with text observations
    optimized for LLM agents.

    Attributes:
        VALID_INGREDIENTS: Set of valid ingredient letters (A-E)
        MAX_STEPS: Maximum steps before episode truncation
        LUCK_FACTOR: Probability of "bad luck" on certain recipes (10%)
    """

    # Class constants
    VALID_INGREDIENTS: frozenset = frozenset({'A', 'B', 'C', 'D', 'E'})
    MAX_STEPS: int = 100
    LUCK_FACTOR: float = 0.10  # 10% chance of sludge instead of gold

    def __init__(self, seed: Optional[int] = None):
        """
        Initialize the alchemy lab.

        Args:
            seed: Optional random seed for reproducibility.
                  If None, uses system randomness.
        """
        self._rng = random.Random(seed)
        self._recipe_registry = build_recipe_registry()
        self._init_state()

    def _init_state(self) -> None:
        """Initialize or reset all state variables."""
        self._inventory: Set[str] = set(self.VALID_INGREDIENTS)
        self._pot_contents: List[str] = []
        self._heat_level: HeatLevel = HeatLevel.OFF
        self._is_stirred: bool = False
        self._step_count: int = 0
        self._is_terminated: bool = False
        self._death_cause: Optional[str] = None
        self._victory: bool = False
        self._total_reward: float = 0.0
        self._last_result: Optional[str] = None
        self._last_error: Optional[str] = None

    def reset(self, seed: Optional[int] = None) -> Tuple[str, Dict[str, Any]]:
        """
        Reset the environment to initial state.

        Args:
            seed: Optional new random seed.

        Returns:
            observation: Text description of initial state
            info: Dictionary with metadata
        """
        if seed is not None:
            self._rng = random.Random(seed)

        self._init_state()
        return self._generate_observation(), self._generate_info()

    def step(self, action: str) -> Tuple[str, float, bool, Dict[str, Any]]:
        """
        Execute an action in the environment.

        Args:
            action: Text command. Valid formats:
                - "add(X)" where X is an ingredient A-E
                - "set_heat(level)" where level is off/low/high
                - "stir()" to stir the pot contents
                - "reset()" to empty the pot

        Returns:
            observation: Text description of current state
            reward: Numeric reward for this step
            done: Whether episode has ended (terminated or truncated)
            info: Dictionary with additional information including:
                - terminated: Episode ended due to success/failure
                - truncated: Episode ended due to max steps
        """
        self._last_error = None
        self._last_result = None

        # Cannot act after terminal state
        if self._is_terminated:
            return (
                self._generate_observation(),
                0.0,
                True,
                self._generate_info()
            )

        self._step_count += 1
        reward = 0.0

        # Parse and execute action
        try:
            action_type, action_args = self._parse_action(action)
            reward = self._execute_action(action_type, action_args)
        except InvalidActionError as e:
            self._last_error = str(e)
            reward = -1.0  # Small penalty for invalid actions

        # Check for truncation
        truncated = self._step_count >= self.MAX_STEPS and not self._is_terminated
        done = self._is_terminated or truncated

        self._total_reward += reward

        info = self._generate_info()
        info['truncated'] = truncated

        return (
            self._generate_observation(),
            reward,
            done,
            info
        )

    def _parse_action(self, action: str) -> Tuple[str, List[str]]:
        """
        Parse action string into action type and arguments.

        Args:
            action: Raw action string from agent

        Returns:
            Tuple of (action_type, list_of_arguments)

        Raises:
            InvalidActionError: If action format is invalid
        """
        if not action or not action.strip():
            raise InvalidActionError("Empty action received")

        action = action.strip()

        # Pattern: action_name(arg1, arg2, ...)
        match = re.match(r'^(\w+)\s*\(\s*(.*?)\s*\)$', action, re.IGNORECASE)
        if not match:
            raise InvalidActionError(
                f"Malformed action: '{action}'. "
                f"Expected format: action(args) e.g., add(A), set_heat(low), stir()"
            )

        action_type = match.group(1).lower()
        args_str = match.group(2)

        # Parse arguments (handle empty args)
        if args_str:
            args = [arg.strip() for arg in args_str.split(',')]
        else:
            args = []

        return action_type, args

    def _execute_action(self, action_type: str, args: List[str]) -> float:
        """
        Execute a parsed action.

        Args:
            action_type: The action name (add, set_heat, stir, reset)
            args: List of string arguments

        Returns:
            Reward value for the action

        Raises:
            InvalidActionError: If action or arguments are invalid
        """
        if action_type == 'add':
            return self._action_add(args)
        elif action_type == 'set_heat':
            return self._action_set_heat(args)
        elif action_type == 'stir':
            return self._action_stir()
        elif action_type == 'reset':
            return self._action_reset_pot()
        else:
            raise InvalidActionError(
                f"Unknown action: '{action_type}'. "
                f"Valid actions: add, set_heat, stir, reset"
            )

    def _action_add(self, args: List[str]) -> float:
        """Add an ingredient to the pot."""
        if len(args) != 1:
            raise InvalidActionError(
                f"add() requires exactly one ingredient, got {len(args)}"
            )

        ingredient = args[0].upper()

        if ingredient not in self.VALID_INGREDIENTS:
            raise InvalidIngredientError(
                f"Unknown ingredient: '{ingredient}'. "
                f"Valid ingredients: {', '.join(sorted(self.VALID_INGREDIENTS))}"
            )

        if ingredient not in self._inventory:
            raise IngredientNotAvailableError(
                f"Ingredient '{ingredient}' is not available. "
                f"It may already be in the pot or used up."
            )

        if ingredient in self._pot_contents:
            raise InvalidActionError(
                f"Ingredient '{ingredient}' is already in the pot"
            )

        # Add ingredient
        self._inventory.remove(ingredient)
        self._pot_contents.append(ingredient)
        self._is_stirred = False  # Adding resets stirred state

        return 0.0

    def _action_set_heat(self, args: List[str]) -> float:
        """Set the burner heat level."""
        if len(args) != 1:
            raise InvalidActionError(
                f"set_heat() requires exactly one level, got {len(args)}"
            )

        level_str = args[0].lower()
        level_map = {
            'off': HeatLevel.OFF,
            'low': HeatLevel.LOW,
            'high': HeatLevel.HIGH,
        }

        if level_str not in level_map:
            raise InvalidActionError(
                f"Invalid heat level: '{level_str}'. "
                f"Valid levels: off, low, high"
            )

        self._heat_level = level_map[level_str]
        return 0.0

    def _action_stir(self) -> float:
        """Stir the pot contents and check for recipe matches."""
        if not self._pot_contents:
            raise InvalidActionError("Cannot stir an empty pot")

        # If already stirred and pot contains a result (not raw ingredients),
        # stirring again does nothing
        if self._is_stirred and self._last_result is not None:
            return 0.0

        self._is_stirred = True

        # Check recipes and return reward
        return self._check_recipes()

    def _action_reset_pot(self) -> float:
        """Empty the pot and turn off heat. Ingredients are lost."""
        self._pot_contents = []
        self._heat_level = HeatLevel.OFF
        self._is_stirred = False
        self._last_result = None
        return 0.0

    def _check_recipes(self) -> float:
        """
        Check if current pot state matches any recipe.

        Returns:
            Reward from matched recipe, or 0 if no match
        """
        pot_set = frozenset(self._pot_contents)

        for recipe in self._recipe_registry:
            if recipe.matches(pot_set, self._heat_level, self._is_stirred):
                return recipe.execute(self)

        # No recipe matched - produce murky mixture
        self._pot_contents = ['Murky Mixture']
        self._last_result = 'Murky Mixture'
        return 0.0

    def _get_state(self) -> LabState:
        """Get immutable state snapshot for observation formatting."""
        return LabState(
            inventory=set(self._inventory),
            pot_contents=list(self._pot_contents),
            heat_level=self._heat_level,
            is_stirred=self._is_stirred,
            step_count=self._step_count,
            is_terminated=self._is_terminated,
            death_cause=self._death_cause,
            victory=self._victory
        )

    def _generate_observation(self) -> str:
        """Generate LLM-friendly text observation."""
        obs = format_observation(self._get_state())

        # Append error message if there was one
        if self._last_error:
            obs += f"\n\n[ERROR: {self._last_error}]"

        return obs

    def _generate_info(self) -> Dict[str, Any]:
        """Generate info dictionary with metadata."""
        return {
            'step_count': self._step_count,
            'total_reward': self._total_reward,
            'pot_contents': list(self._pot_contents),
            'heat_level': self._heat_level.name,
            'is_stirred': self._is_stirred,
            'inventory': sorted(list(self._inventory)),
            'terminated': self._is_terminated,
            'truncated': False,  # Set by step() if applicable
            'victory': self._victory,
            'death_cause': self._death_cause,
            'last_result': self._last_result,
            'last_error': self._last_error
        }

    def render(self) -> str:
        """
        Render the current state as text.

        Alias for getting the observation without stepping.
        """
        return self._generate_observation()

    def get_valid_actions(self) -> List[str]:
        """
        Get list of currently valid actions.

        Useful for agents that want to enumerate possibilities.
        """
        if self._is_terminated:
            return []

        actions = []

        # Add actions for available ingredients
        for ingredient in sorted(self._inventory):
            if ingredient not in self._pot_contents:
                actions.append(f"add({ingredient})")

        # Heat actions
        actions.extend(["set_heat(off)", "set_heat(low)", "set_heat(high)"])

        # Stir (only if pot has contents)
        if self._pot_contents:
            actions.append("stir()")

        # Reset
        actions.append("reset()")

        return actions
