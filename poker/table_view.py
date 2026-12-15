"""Etap rozdania i to, co gracz widzi przy stole."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .card import Card


class Stage(Enum):
    WAITING = "Oczekiwanie"
    PRE_FLOP = "Pre-flop"
    FLOP = "Flop"
    TURN = "Turn"
    RIVER = "River"
    SHOWDOWN = "Showdown"


@dataclass(frozen=True)
class TableView:
    """Migawka stołu przekazywana graczowi przy podejmowaniu decyzji.
    Gracz nie dostaje obiektu Game, więc nie może go zmienić."""

    stage: Stage
    board: tuple[Card, ...]
    pot: int
    current_bet: int  # najwyższa stawka w tej rundzie licytacji
    to_call: int  # ile gracz musi dopłacić
    min_raise: int  # minimalne podbicie
    chips: int  # żetony gracza
