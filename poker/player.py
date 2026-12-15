"""Gracze: klasa abstrakcyjna i człowiek przy stole."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .action import Action
from .card import Card
from .chips import ChipStack
from .errors import InvalidActionError, PokerError
from .table_view import TableView


class Player(ABC):
    """Wspólna część każdego gracza: nazwa, żetony, karty i stawki.
    Sposób podejmowania decyzji (decide) zależy od rodzaju gracza."""

    def __init__(self, name: str, chips: int) -> None:
        if not isinstance(name, str) or not name.strip():
            raise PokerError("Gracz musi mieć nazwę")
        self._name = name
        self._stack = ChipStack(chips)  # kompozycja
        self._hole_cards: list[Card] = []
        self._folded = False
        self._round_bet = 0  # postawione w bieżącej rundzie licytacji
        self._hand_bet = 0  # postawione w całym rozdaniu (do side potów)

    @abstractmethod
    def decide(self, view: TableView) -> Action | None:
        """Zwraca ruch albo None, gdy gracz jeszcze się nie zdecydował."""

    @property
    @abstractmethod
    def kind(self) -> str:
        """Opis rodzaju gracza pokazywany w GUI."""

    @property
    def is_human(self) -> bool:
        return False

    @property
    def name(self) -> str:
        return self._name

    @property
    def chips(self) -> int:
        return self._stack.amount

    @property
    def hole_cards(self) -> tuple[Card, ...]:
        return tuple(self._hole_cards)

    @property
    def has_folded(self) -> bool:
        return self._folded

    @property
    def round_bet(self) -> int:
        return self._round_bet

    @property
    def hand_bet(self) -> int:
        return self._hand_bet

    @property
    def in_hand(self) -> bool:
        """Dostał karty i nie spasował."""
        return not self._folded and len(self._hole_cards) == 2

    @property
    def is_all_in(self) -> bool:
        return self.in_hand and self._stack.is_empty

    @property
    def can_act(self) -> bool:
        return self.in_hand and not self._stack.is_empty

    def receive_card(self, card: Card) -> None:
        if len(self._hole_cards) >= 2:
            raise InvalidActionError(f"{self._name} ma już dwie karty")
        self._hole_cards.append(card)

    def bet(self, amount: int) -> int:
        """Przenosi żetony ze stosu gracza do stawki. Rzuca wyjątek,
        gdy kwota jest niepoprawna albo gracz ma za mało żetonów."""
        taken = self._stack.take(amount)
        self._round_bet += taken
        self._hand_bet += taken
        return taken

    def fold(self) -> None:
        self._folded = True

    def win_chips(self, amount: int) -> None:
        self._stack.add(amount)

    def start_new_hand(self) -> None:
        self._hole_cards.clear()
        self._folded = False
        self._round_bet = 0
        self._hand_bet = 0

    def start_new_round(self) -> None:
        self._round_bet = 0


class HumanPlayer(Player):
    """Człowiek: ruch przychodzi z GUI przez submit(), a decide()
    zwraca go grze. Do tego czasu decide() zwraca None i gra czeka."""

    def __init__(self, name: str, chips: int) -> None:
        super().__init__(name, chips)
        self._pending: Action | None = None

    def submit(self, action: Action) -> None:
        if not isinstance(action, Action):
            raise InvalidActionError("To nie jest ruch")
        self._pending = action

    def decide(self, view: TableView) -> Action | None:
        action, self._pending = self._pending, None
        return action

    @property
    def kind(self) -> str:
        return "Gracz"

    @property
    def is_human(self) -> bool:
        return True
