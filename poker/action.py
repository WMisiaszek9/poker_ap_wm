"""Ruch gracza w licytacji."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .errors import InvalidActionError, InvalidAmountError


class ActionType(Enum):
    FOLD = "pas"
    CHECK = "czekam"
    CALL = "sprawdzam"
    RAISE = "podbijam"


@dataclass(frozen=True)
class Action:
    """Decyzja gracza. Dla RAISE amount to kwota podbicia ponad
    to, co trzeba dopłacić; dla pozostałych ruchów amount = 0."""

    type: ActionType
    amount: int = 0

    def __post_init__(self) -> None:
        if self.type is ActionType.RAISE:
            if isinstance(self.amount, bool) or not isinstance(self.amount, int) or self.amount <= 0:
                raise InvalidAmountError(f"Podbicie musi być dodatnie, podano {self.amount!r}")
        elif self.amount != 0:
            raise InvalidActionError(f"Ruch {self.type.value} nie przyjmuje kwoty")

    @classmethod
    def fold(cls) -> Action:
        return cls(ActionType.FOLD)

    @classmethod
    def check(cls) -> Action:
        return cls(ActionType.CHECK)

    @classmethod
    def call(cls) -> Action:
        return cls(ActionType.CALL)

    @classmethod
    def raise_by(cls, amount: int) -> Action:
        return cls(ActionType.RAISE, amount)
