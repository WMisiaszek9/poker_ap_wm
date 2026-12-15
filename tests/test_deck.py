import random

import pytest

from poker.card import Card
from poker.deck import Deck
from poker.errors import EmptyDeckError, InvalidCardError


def draw_all(deck):
    return [deck.draw() for _ in range(len(deck))]


def test_full_deck_has_52_unique_cards():
    deck = Deck()
    assert len(deck) == 52
    cards = draw_all(deck)
    assert len(set(cards)) == 52
    assert len(deck) == 0


def test_draw_from_empty_deck_raises():
    deck = Deck([Card.from_string("As")])
    deck.draw()
    with pytest.raises(EmptyDeckError):
        deck.draw()


def test_same_seed_gives_same_order():
    a, b = Deck(), Deck()
    a.shuffle(random.Random(42))
    b.shuffle(random.Random(42))
    assert draw_all(a) == draw_all(b)


def test_shuffle_changes_order():
    shuffled = Deck()
    shuffled.shuffle(random.Random(7))
    assert draw_all(shuffled) != draw_all(Deck())


def test_stacked_deck_draws_in_given_order():
    order = [Card.from_string(t) for t in ("As", "Kd", "2c")]
    deck = Deck(order)
    assert draw_all(deck) == order


def test_stacked_deck_rejects_duplicates():
    with pytest.raises(InvalidCardError):
        Deck([Card.from_string("As"), Card.from_string("As")])


def test_stacked_deck_rejects_non_cards():
    with pytest.raises(InvalidCardError):
        Deck(["As"])


def test_reset_restores_full_deck():
    deck = Deck()
    deck.draw()
    deck.reset()
    assert len(deck) == 52
