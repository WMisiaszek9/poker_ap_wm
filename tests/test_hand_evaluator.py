import pytest

from poker.card import Card
from poker.errors import InvalidCardError
from poker.hand_evaluator import HandCategory, evaluate_best, evaluate_five


def cards(text):
    return [Card.from_string(t) for t in text.split()]


@pytest.mark.parametrize(
    "hand, category, tiebreakers",
    [
        ("As Kd 9c 7h 3s", HandCategory.HIGH_CARD, (14, 13, 9, 7, 3)),
        ("Ah Ad 9c 7h 3s", HandCategory.ONE_PAIR, (14, 9, 7, 3)),
        ("Ah Ad 9c 9h 3s", HandCategory.TWO_PAIR, (14, 9, 3)),
        ("7h 7d 7c Kh 3s", HandCategory.THREE_OF_A_KIND, (7, 13, 3)),
        ("9c 8d 7h 6s 5c", HandCategory.STRAIGHT, (9,)),
        ("Ac 2d 3h 4s 5c", HandCategory.STRAIGHT, (5,)),
        ("Ah Jh 9h 4h 2h", HandCategory.FLUSH, (14, 11, 9, 4, 2)),
        ("Kh Kd Kc 4h 4s", HandCategory.FULL_HOUSE, (13, 4)),
        ("9h 9d 9c 9s 2h", HandCategory.FOUR_OF_A_KIND, (9, 2)),
        ("9h 8h 7h 6h 5h", HandCategory.STRAIGHT_FLUSH, (9,)),
    ],
)
def test_recognises_every_category(hand, category, tiebreakers):
    value = evaluate_five(cards(hand))
    assert value.category is category
    assert value.tiebreakers == tiebreakers


def test_categories_are_ordered():
    hands = [
        "As Kd 9c 7h 3s", "Ah Ad 9c 7h 3s", "Ah Ad 9c 9h 3s", "7h 7d 7c Kh 3s",
        "9c 8d 7h 6s 5c", "Ah Jh 9h 4h 2h", "Kh Kd Kc 4h 4s", "9h 9d 9c 9s 2h",
        "9h 8h 7h 6h 5h",
    ]
    values = [evaluate_five(cards(h)) for h in hands]
    assert values == sorted(values)
    assert len(set(values)) == len(values)


def test_wheel_is_lowest_straight():
    assert evaluate_five(cards("Ac 2d 3h 4s 5c")) < evaluate_five(cards("2c 3d 4h 5s 6c"))


def test_no_wrap_around_straight():
    assert evaluate_five(cards("Qc Kd Ah 2s 3c")).category is HandCategory.HIGH_CARD


def test_kicker_decides():
    assert evaluate_five(cards("Ah Ad Kc 7h 3s")) > evaluate_five(cards("Ah Ad Qc 7h 3s"))


def test_same_ranks_different_suits_tie():
    assert evaluate_five(cards("Ah Kd 9c 7h 3s")) == evaluate_five(cards("As Kh 9d 7c 3h"))


def test_royal_flush_description():
    assert evaluate_five(cards("Ah Kh Qh Jh Th")).describe() == "Poker królewski"
    assert evaluate_five(cards("9h 8h 7h 6h 5h")).describe() == "Poker"


def test_best_of_seven_prefers_flush_over_straight():
    value = evaluate_best(cards("2h 3h 4h 5h 9h Kc 6d"))
    assert value.category is HandCategory.FLUSH
    assert value.tiebreakers[0] == 9


def test_best_of_seven_finds_full_house():
    value = evaluate_best(cards("Kh Kd 4c 4h Ks 2c 9d"))
    assert value.category is HandCategory.FULL_HOUSE


@pytest.mark.parametrize("hand", ["As Kd 9c 7h", "As Kd 9c 7h 3s 2c 4d 5h"])
def test_best_rejects_wrong_card_count(hand):
    with pytest.raises(InvalidCardError):
        evaluate_best(cards(hand))


def test_five_rejects_wrong_card_count():
    with pytest.raises(InvalidCardError):
        evaluate_five(cards("As Kd 9c 7h 3s 2c"))


def test_rejects_duplicate_cards():
    with pytest.raises(InvalidCardError):
        evaluate_five(cards("As As 9c 7h 3s"))
    with pytest.raises(InvalidCardError):
        evaluate_best(cards("As Kd 9c 7h 3s As"))
