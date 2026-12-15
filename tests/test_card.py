import pytest

from poker.card import Card, Rank, Suit
from poker.errors import InvalidCardError


def test_card_keeps_rank_and_suit():
    card = Card(Rank.ACE, Suit.SPADES)
    assert card.rank is Rank.ACE
    assert card.suit is Suit.SPADES
    assert str(card) == "As"


@pytest.mark.parametrize(
    "text, rank, suit",
    [
        ("As", Rank.ACE, Suit.SPADES),
        ("Td", Rank.TEN, Suit.DIAMONDS),
        ("10h", Rank.TEN, Suit.HEARTS),
        ("2c", Rank.TWO, Suit.CLUBS),
        ("kH", Rank.KING, Suit.HEARTS),
    ],
)
def test_from_string_parses_valid_cards(text, rank, suit):
    card = Card.from_string(text)
    assert (card.rank, card.suit) == (rank, suit)


@pytest.mark.parametrize("text", ["", "A", "1s", "Ax", "Asd", "11h", "  ", None, 42])
def test_from_string_rejects_invalid_text(text):
    with pytest.raises(InvalidCardError):
        Card.from_string(text)


def test_constructor_rejects_wrong_types():
    with pytest.raises(InvalidCardError):
        Card(14, Suit.SPADES)
    with pytest.raises(InvalidCardError):
        Card(Rank.ACE, "s")


def test_to_string_and_from_string_are_inverse():
    for suit in Suit:
        for rank in Rank:
            card = Card(rank, suit)
            assert Card.from_string(str(card)) == card


def test_rank_is_read_only():
    card = Card(Rank.ACE, Suit.SPADES)
    with pytest.raises(AttributeError):
        card.rank = Rank.TWO


def test_equal_cards_have_equal_hash():
    assert Card.from_string("Qh") == Card(Rank.QUEEN, Suit.HEARTS)
    assert len({Card.from_string("Qh"), Card(Rank.QUEEN, Suit.HEARTS)}) == 1
    assert Card.from_string("Qh") != Card.from_string("Qd")


def test_red_suits():
    assert Suit.HEARTS.is_red and Suit.DIAMONDS.is_red
    assert not Suit.SPADES.is_red and not Suit.CLUBS.is_red


def test_ten_label_is_two_digits():
    assert Rank.TEN.label == "10"
    assert Rank.ACE.label == "A"
