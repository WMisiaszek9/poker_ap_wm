"""Wersja konsolowa (v0.1.0): rozdanie kart, decyzje botów i ocena układów.
Okno graficzne dojdzie w kolejnych wersjach."""

import random

from poker.bots import AggressiveBot, CautiousBot
from poker.deck import Deck
from poker.hand_evaluator import evaluate_best
from poker.player import HumanPlayer
from poker.table_view import Stage, TableView


def main() -> None:
    players = [
        HumanPlayer("Ty", 1000),
        CautiousBot("Bogdan", 1000),
        AggressiveBot("Zenek", 1000),
        CautiousBot("Halinka", 1000),
    ]
    deck = Deck()
    deck.shuffle(random.Random())
    for _ in range(2):
        for player in players:
            player.receive_card(deck.draw())

    print("=== POKER: Texas Hold'em (v0.1.0) ===\n")
    view = TableView(Stage.PRE_FLOP, (), pot=30, current_bet=20, to_call=20, min_raise=20, chips=1000)
    for player in players:
        cards = " ".join(str(card) for card in player.hole_cards)
        decision = player.decide(view)  # polimorfizm: każdy gracz decyduje po swojemu
        move = decision.type.value if decision else "(czeka na ruch)"
        print(f"{player.name:<8} [{player.kind}]  {cards}  ->  {move}")

    board = [deck.draw() for _ in range(5)]
    print("\nStół:", " ".join(str(card) for card in board))
    values = {player.name: evaluate_best([*player.hole_cards, *board]) for player in players}
    for name, value in values.items():
        print(f"{name:<8} {value.describe()}")
    best = max(values.values())
    winners = [name for name, value in values.items() if value == best]
    print("\nWygrywa:", ", ".join(winners))
    input("\nNaciśnij Enter, żeby zakończyć...")


if __name__ == "__main__":
    main()
