"""Własne wyjątki gry.

Wszystkie dziedziczą po PokerError, więc GUI może złapać każdy błąd
gry w jednym miejscu i pokazać graczowi komunikat zamiast się wysypać.
"""


class PokerError(Exception):
    """Bazowy wyjątek całej domeny."""


class InvalidCardError(PokerError):
    """Niepoprawna karta: zły zapis, wartość spoza zakresu albo duplikat."""


class EmptyDeckError(PokerError):
    """Próba pobrania karty z pustej talii."""

    def __init__(self) -> None:
        super().__init__("Talia jest pusta")


class InvalidAmountError(PokerError):
    """Kwota zerowa, ujemna albo nie będąca liczbą całkowitą."""


class InsufficientChipsError(PokerError):
    """Gracz chce postawić więcej żetonów, niż ma."""

    def __init__(self, requested: int, available: int) -> None:
        super().__init__(f"Za mało żetonów: potrzeba {requested}, dostępne {available}")
        self.requested = requested
        self.available = available


class InvalidActionError(PokerError):
    """Ruch niezgodny z zasadami, np. czekanie, gdy trzeba dopłacić."""
