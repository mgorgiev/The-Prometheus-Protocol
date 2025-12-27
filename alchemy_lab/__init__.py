"""
Alchemy Lab - A text-based environment for AI agent testing.

This package provides a deterministic state machine that simulates an
alchemy lab where AI agents can experiment with combining ingredients,
adjusting heat, and discovering recipes.

Example:
    >>> from alchemy_lab import AlchemyLab
    >>> env = AlchemyLab(seed=42)
    >>> obs, info = env.reset()
    >>> print(obs)
    >>> obs, reward, done, info = env.step("add(A)")
"""

from .environment import AlchemyLab, HeatLevel, LabState
from .exceptions import (
    AlchemyLabError,
    InvalidActionError,
    InvalidIngredientError,
    IngredientNotAvailableError
)

__version__ = "0.1.0"
__all__ = [
    "AlchemyLab",
    "HeatLevel",
    "LabState",
    "AlchemyLabError",
    "InvalidActionError",
    "InvalidIngredientError",
    "IngredientNotAvailableError",
]
