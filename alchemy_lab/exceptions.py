"""Custom exceptions for the Alchemy Lab environment."""


class AlchemyLabError(Exception):
    """Base exception for all alchemy lab errors."""
    pass


class InvalidActionError(AlchemyLabError):
    """Raised when an invalid or malformed action is attempted."""
    pass


class InvalidIngredientError(InvalidActionError):
    """Raised when an unknown ingredient is referenced."""
    pass


class IngredientNotAvailableError(InvalidActionError):
    """Raised when an ingredient is not in inventory."""
    pass
