"""Karta do gry: ranga i kolor."""

from __future__ import annotations

from enum import Enum, IntEnum

from .errors import InvalidCardError


class Suit(Enum):
    CLUBS = "c"
    DIAMONDS = "d"
    HEARTS = "h"
    SPADES = "s"

    @property
    def is_red(self) -> bool:
        return self in (Suit.HEARTS, Suit.DIAMONDS)


class Rank(IntEnum):
    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    EIGHT = 8
    NINE = 9
    TEN = 10
    JACK = 11
    QUEEN = 12
    KING = 13
    ACE = 14

    @property
    def symbol(self) -> str:
        """Jeden znak: 2-9, T, J, Q, K, A."""
        return {10: "T", 11: "J", 12: "Q", 13: "K", 14: "A"}.get(self.value, str(self.value))

    @property
    def label(self) -> str:
        """Napis na karcie w GUI (dziesiątka jako "10")."""
        return "10" if self is Rank.TEN else self.symbol


_RANK_BY_TEXT = {rank.symbol: rank for rank in Rank} | {"10": Rank.TEN}
_SUIT_BY_TEXT = {suit.value: suit for suit in Suit}


class Card:
    """Niezmienna karta. Konstruktor odrzuca złe dane, więc każda
    istniejąca karta jest poprawna, a ranga i kolor są tylko do odczytu."""

    __slots__ = ("_rank", "_suit")

    def __init__(self, rank: Rank, suit: Suit) -> None:
        if not isinstance(rank, Rank):
            raise InvalidCardError(f"Niepoprawna ranga: {rank!r}")
        if not isinstance(suit, Suit):
            raise InvalidCardError(f"Niepoprawny kolor: {suit!r}")
        self._rank = rank
        self._suit = suit

    @classmethod
    def from_string(cls, text: str) -> Card:
        """Tworzy kartę z zapisu typu "As", "Td", "10h" (wielkość liter dowolna)."""
        if not isinstance(text, str) or len(text) not in (2, 3):
            raise InvalidCardError(f"Niepoprawny zapis karty: {text!r}")
        rank = _RANK_BY_TEXT.get(text[:-1].upper())
        suit = _SUIT_BY_TEXT.get(text[-1].lower())
        if rank is None or suit is None:
            raise InvalidCardError(f"Niepoprawny zapis karty: {text!r}")
        return cls(rank, suit)

    @property
    def rank(self) -> Rank:
        return self._rank

    @property
    def suit(self) -> Suit:
        return self._suit

    def __str__(self) -> str:
        return self._rank.symbol + self._suit.value

    def __repr__(self) -> str:
        return f"Card('{self}')"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Card):
            return NotImplemented
        return self._rank == other._rank and self._suit == other._suit

    def __hash__(self) -> int:
        return hash((self._rank, self._suit))
