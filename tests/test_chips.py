import pytest

from poker.chips import ChipStack
from poker.errors import InsufficientChipsError, InvalidAmountError


def test_starts_with_given_amount():
    assert ChipStack(100).amount == 100
    assert ChipStack().is_empty


@pytest.mark.parametrize("bad", [-1, 1.5, "100", None, True])
def test_rejects_invalid_initial_amount(bad):
    with pytest.raises(InvalidAmountError):
        ChipStack(bad)


def test_add_increases_amount():
    stack = ChipStack(10)
    stack.add(5)
    assert stack.amount == 15


@pytest.mark.parametrize("bad", [0, -5])
def test_add_rejects_non_positive(bad):
    stack = ChipStack(10)
    with pytest.raises(InvalidAmountError):
        stack.add(bad)
    assert stack.amount == 10


def test_take_exact_amount_empties_stack():
    stack = ChipStack(50)
    assert stack.take(50) == 50
    assert stack.is_empty


def test_take_more_than_available_raises_and_keeps_state():
    stack = ChipStack(30)
    with pytest.raises(InsufficientChipsError) as error:
        stack.take(31)
    assert error.value.requested == 31
    assert error.value.available == 30
    assert stack.amount == 30


def test_take_rejects_zero():
    with pytest.raises(InvalidAmountError):
        ChipStack(30).take(0)


def test_take_all():
    stack = ChipStack(70)
    assert stack.take_all() == 70
    assert stack.take_all() == 0
