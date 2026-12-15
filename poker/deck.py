"""Talia kart."""

from __future__ import annotations

import random
from collections.abc import Iterable

from .card import Card, Rank, Suit
from .errors import EmptyDeckError, InvalidCardError


class Deck:
    """Talia złożona z obiektów Card (kompozycja). Pilnuje, żeby żadna
    karta się nie powtórzyła, a karty da się tylko dobierać z wierzchu."""

    def __init__(self, cards: Iterable[Card] | None = None) -> None:
        """Bez argumentu: pełna talia 52 kart.
        Z listą: talia o zadanej kolejności, pierwsza karta listy zostanie
        dobrana jako pierwsza (przydaje się w testach)."""
        if cards is None:
            self.reset()
            return
        cards = list(cards)
        if not all(isinstance(card, Card) for card in cards):
            raise InvalidCardError("Talia może zawierać tylko karty")
        if len(set(cards)) != len(cards):
            raise InvalidCardError("Ta sama karta występuje w talii dwa razy")
        self._cards = list(reversed(cards))  # wierzch talii = koniec listy

    def reset(self) -> None:
        """Przywraca pełną, uporządkowaną talię."""
        self._cards = [Card(rank, suit) for suit in Suit for rank in Rank]
        self._cards.reverse()

    def shuffle(self, rng: random.Random) -> None:
        """Tasuje talię. Generator podajemy z zewnątrz, żeby testy
        mogły użyć stałego ziarna i dostać powtarzalny wynik."""
        rng.shuffle(self._cards)

    def draw(self) -> Card:
        if not self._cards:
            raise EmptyDeckError()
        return self._cards.pop()

    def __len__(self) -> int:
        return len(self._cards)
