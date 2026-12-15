import pytest

from poker.action import Action, ActionType
from poker.card import Card
from poker.errors import (
    InsufficientChipsError,
    InvalidActionError,
    InvalidAmountError,
    PokerError,
)
from poker.player import HumanPlayer, Player
from poker.table_view import Stage, TableView

VIEW = TableView(Stage.PRE_FLOP, (), pot=30, current_bet=20, to_call=20, min_raise=20, chips=1000)


def test_player_is_abstract():
    with pytest.raises(TypeError):
        Player("X", 100)


@pytest.mark.parametrize("name", ["", "   ", None])
def test_player_needs_name(name):
    with pytest.raises(PokerError):
        HumanPlayer(name, 100)


def test_negative_chips_rejected():
    with pytest.raises(InvalidAmountError):
        HumanPlayer("Ola", -1)


def test_receives_at_most_two_cards():
    player = HumanPlayer("Ola", 100)
    player.receive_card(Card.from_string("As"))
    player.receive_card(Card.from_string("Kd"))
    assert player.in_hand
    with pytest.raises(InvalidActionError):
        player.receive_card(Card.from_string("2c"))


def test_bet_moves_chips_and_tracks_totals():
    player = HumanPlayer("Ola", 100)
    player.bet(30)
    player.start_new_round()
    player.bet(20)
    assert player.chips == 50
    assert player.round_bet == 20
    assert player.hand_bet == 50


def test_bet_more_than_chips_raises_and_keeps_state():
    player = HumanPlayer("Ola", 100)
    with pytest.raises(InsufficientChipsError):
        player.bet(101)
    assert player.chips == 100
    assert player.hand_bet == 0


def test_all_in_and_fold_flags():
    player = HumanPlayer("Ola", 10)
    player.receive_card(Card.from_string("As"))
    player.receive_card(Card.from_string("Kd"))
    player.bet(10)
    assert player.is_all_in and not player.can_act
    player.fold()
    assert player.has_folded and not player.in_hand


def test_new_hand_clears_state():
    player = HumanPlayer("Ola", 100)
    player.receive_card(Card.from_string("As"))
    player.bet(10)
    player.fold()
    player.start_new_hand()
    assert player.hole_cards == ()
    assert not player.has_folded
    assert player.round_bet == player.hand_bet == 0


def test_human_waits_until_action_submitted():
    player = HumanPlayer("Ola", 100)
    assert player.decide(VIEW) is None
    player.submit(Action.call())
    assert player.decide(VIEW) == Action.call()
    assert player.decide(VIEW) is None  # ruch zużyty


def test_human_rejects_non_action():
    with pytest.raises(InvalidActionError):
        HumanPlayer("Ola", 100).submit("call")


def test_action_validation():
    assert Action.raise_by(40).amount == 40
    assert Action.fold().type is ActionType.FOLD
    with pytest.raises(InvalidAmountError):
        Action.raise_by(0)
    with pytest.raises(InvalidActionError):
        Action(ActionType.CALL, 10)
