"""Ocena układów pokerowych."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from enum import IntEnum
from itertools import combinations

from .card import Card
from .errors import InvalidCardError


class HandCategory(IntEnum):
    HIGH_CARD = 0
    ONE_PAIR = 1
    TWO_PAIR = 2
    THREE_OF_A_KIND = 3
    STRAIGHT = 4
    FLUSH = 5
    FULL_HOUSE = 6
    FOUR_OF_A_KIND = 7
    STRAIGHT_FLUSH = 8


CATEGORY_NAMES = {
    HandCategory.HIGH_CARD: "Wysoka karta",
    HandCategory.ONE_PAIR: "Para",
    HandCategory.TWO_PAIR: "Dwie pary",
    HandCategory.THREE_OF_A_KIND: "Trójka",
    HandCategory.STRAIGHT: "Strit",
    HandCategory.FLUSH: "Kolor",
    HandCategory.FULL_HOUSE: "Full",
    HandCategory.FOUR_OF_A_KIND: "Kareta",
    HandCategory.STRAIGHT_FLUSH: "Poker",
}


@dataclass(frozen=True, order=True)
class HandValue:
    """Siła układu. Porównuje się najpierw kategorię, potem rangi
    rozstrzygające (np. para asów z królem > para asów z damą)."""

    category: HandCategory
    tiebreakers: tuple[int, ...]

    def describe(self) -> str:
        if self.category is HandCategory.STRAIGHT_FLUSH and self.tiebreakers[0] == 14:
            return "Poker królewski"
        return CATEGORY_NAMES[self.category]


def _ensure_unique(cards: list[Card]) -> None:
    if len(set(cards)) != len(cards):
        raise InvalidCardError("Ta sama karta występuje w układzie dwa razy")


def evaluate_five(cards: Iterable[Card]) -> HandValue:
    """Ocenia dokładnie 5 kart."""
    cards = list(cards)
    if len(cards) != 5:
        raise InvalidCardError(f"Układ musi mieć dokładnie 5 kart, podano {len(cards)}")
    _ensure_unique(cards)

    counts = Counter(card.rank.value for card in cards)
    # grupy (ranga, ile razy) od największej liczności, potem od najwyższej rangi
    groups = sorted(counts.items(), key=lambda item: (item[1], item[0]), reverse=True)
    order = tuple(rank for rank, _ in groups)
    shape = [count for _, count in groups]
    is_flush = len({card.suit for card in cards}) == 1

    straight_high = 0
    if len(groups) == 5:
        values = sorted(counts, reverse=True)
        if values[0] - values[4] == 4:
            straight_high = values[0]
        elif values == [14, 5, 4, 3, 2]:  # strit od asa: A-2-3-4-5
            straight_high = 5

    if straight_high and is_flush:
        return HandValue(HandCategory.STRAIGHT_FLUSH, (straight_high,))
    if shape[0] == 4:
        return HandValue(HandCategory.FOUR_OF_A_KIND, order)
    if shape[:2] == [3, 2]:
        return HandValue(HandCategory.FULL_HOUSE, order)
    if is_flush:
        return HandValue(HandCategory.FLUSH, order)
    if straight_high:
        return HandValue(HandCategory.STRAIGHT, (straight_high,))
    if shape[0] == 3:
        return HandValue(HandCategory.THREE_OF_A_KIND, order)
    if shape[:2] == [2, 2]:
        return HandValue(HandCategory.TWO_PAIR, order)
    if shape[0] == 2:
        return HandValue(HandCategory.ONE_PAIR, order)
    return HandValue(HandCategory.HIGH_CARD, order)


def evaluate_best(cards: Iterable[Card]) -> HandValue:
    """Najlepszy układ 5 kart spośród 5-7 (2 karty gracza + stół)."""
    cards = list(cards)
    if not 5 <= len(cards) <= 7:
        raise InvalidCardError(f"Do oceny potrzeba od 5 do 7 kart, podano {len(cards)}")
    _ensure_unique(cards)
    return max(evaluate_five(five) for five in combinations(cards, 5))
