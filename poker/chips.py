"""Stos żetonów gracza."""

from __future__ import annotations

from .errors import InsufficientChipsError, InvalidAmountError


def _check_amount(value: object, *, allow_zero: bool = False) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise InvalidAmountError(f"Kwota musi być liczbą całkowitą, podano {value!r}")
    if value < 0 or (value == 0 and not allow_zero):
        raise InvalidAmountError(f"Niepoprawna kwota: {value}")
    return value


class ChipStack:
    """Hermetyzacja: liczba żetonów jest prywatna i zmienia się tylko
    przez add() i take(), które nie pozwolą zejść poniżej zera."""

    def __init__(self, initial: int = 0) -> None:
        self._amount = _check_amount(initial, allow_zero=True)

    @property
    def amount(self) -> int:
        return self._amount

    @property
    def is_empty(self) -> bool:
        return self._amount == 0

    def add(self, value: int) -> None:
        self._amount += _check_amount(value)

    def take(self, value: int) -> int:
        value = _check_amount(value)
        if value > self._amount:
            raise InsufficientChipsError(value, self._amount)
        self._amount -= value
        return value

    def take_all(self) -> int:
        taken, self._amount = self._amount, 0
        return taken
