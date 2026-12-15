# Poker AP-WM

Gra w pokera **Texas Hold'em** na wirtualne żetony. Docelowo z grafiką i animacjami w pygame.
Autorzy: Olek, Wojtek.

## Stan (v0.1.0)

- karty, talia z tasowaniem, stos żetonów,
- ocena wszystkich układów, od wysokiej karty do pokera królewskiego,
- gracze: człowiek i dwa rodzaje botów (ostrożny, agresywny),
- wersja konsolowa: rozdaje karty, pokazuje decyzje botów i zwycięzcę.

Plan: v0.2.0 to pełna licytacja i przebieg rozdania, v1.0.0 to okno graficzne z animacjami.

## Uruchomienie

Wymagany Python 3.10+.

```
pip install -r requirements.txt
python main.py
```

Gotowy program na **Windows x64** jest w zakładce Releases: `poker-vX.Y.Z-windows-x64.zip`.
Wystarczy rozpakować archiwum i uruchomić `poker.exe`.

## Testy

```
pytest
```

CI (`.github/workflows/ci.yml`) uruchamia testy przy każdym pushu do `main`.
Tag `vX.Y.Z` uruchamia `.github/workflows/release.yml`, który buduje `poker.exe` i publikuje paczkę.

## Diagram klas

```mermaid
classDiagram
    class Card {
        -Rank _rank
        -Suit _suit
        +from_string(text)$ Card
    }
    class Deck {
        -list _cards
        +shuffle(rng)
        +draw() Card
    }
    class ChipStack {
        -int _amount
        +add(value)
        +take(value) int
    }
    class HandValue {
        +HandCategory category
        +tuple tiebreakers
        +describe() str
    }
    class Player {
        <<abstract>>
        -str _name
        -ChipStack _stack
        -list _hole_cards
        +decide(view)* Action
        +bet(amount) int
    }
    class HumanPlayer {
        -Action _pending
        +submit(action)
    }
    class BotPlayer {
        <<abstract>>
        +estimate_strength(hole, board)$ float
        +choose_action(view, strength)* Action
    }
    class CautiousBot
    class AggressiveBot
    class Action
    class TableView
    class PokerError
    class InvalidCardError
    class InvalidActionError
    class InsufficientChipsError

    Player <|-- HumanPlayer
    Player <|-- BotPlayer
    BotPlayer <|-- CautiousBot
    BotPlayer <|-- AggressiveBot
    Player *-- ChipStack
    Player o-- Card
    Deck *-- Card
    BotPlayer ..> HandValue
    Player ..> Action
    Player ..> TableView
    PokerError <|-- InvalidCardError
    PokerError <|-- InvalidActionError
    PokerError <|-- InsufficientChipsError
```

## Koncepcje obiektowe

| Koncepcja | Klasy i pliki | Uzasadnienie |
|---|---|---|
| Hermetyzacja | `ChipStack` (`poker/chips.py`), `Card` (`poker/card.py`), `Player` (`poker/player.py`) | Żetony są prywatne i zmieniają się tylko przez `add()`/`take()`, które nie pozwolą zejść poniżej zera. Karta ma rangę i kolor tylko do odczytu. Stan gracza zmieniają tylko jego metody. |
| Abstrakcja | `Player`, `BotPlayer` (`poker/player.py`, `poker/bots.py`) | Kod gry zna tylko `decide(view)` i nie wie, kto podejmuje decyzję. `BotPlayer` wydziela wspólny schemat bota (ocena siły ręki), a strategię zostawia klasom pochodnym. |
| Dziedziczenie | `Player` → `HumanPlayer`, `BotPlayer` → `CautiousBot`, `AggressiveBot`; `PokerError` → 5 wyjątków (`poker/errors.py`) | Gracze dzielą kod żetonów, kart i stawek, a różnią się sposobem decyzji. Wyjątki tworzą hierarchię, więc można złapać konkretny albo wszystkie naraz. |
| Polimorfizm | `main.py`, `poker/bots.py` | Pętla w `main.py` wywołuje `decide()` na każdym graczu przez wspólny typ `Player`. Człowiek zwraca ruch z interfejsu (albo `None`), a bot wylicza go według swojej strategii. |
| Kompozycja | `Deck` (lista `Card`), `Player` (`ChipStack` i karty) | Obiekty składają się z mniejszych, które same pilnują reguł: talia nie powtórzy karty, a stos żetonów nie zejdzie poniżej zera. |
| Obsługa błędów | `poker/errors.py`, używane we wszystkich klasach domeny | Niepoprawne dane i ruchy zgłaszają własny wyjątek, zanim cokolwiek zmienią w stanie obiektu. Testy sprawdzają, że stan po błędzie zostaje bez zmian. |

## Rejestr użycia LLM

| Plik / fragment | Narzędzie | Do czego użyto i jak zweryfikowano |
|---|---|---|
| `poker/errors.py`, `card.py`, `deck.py`, `chips.py`, `hand_evaluator.py` | Claude | kod wygenerowany przez LLM, użyty bez zmian; przejrzany, sprawdzony testami |
| `poker/action.py`, `table_view.py`, `player.py`, `bots.py`, `main.py` | Claude | kod wygenerowany przez LLM, użyty bez zmian; przejrzany, sprawdzony testami i uruchomieniem |
| `tests/*.py` | Claude | testy wygenerowane przez LLM, użyte bez zmian; przechodzą lokalnie i w CI |
| `.github/workflows/*.yml`, `pyproject.toml`, `requirements.txt`, `.gitignore`, `README.md` | Claude | konfiguracja i dokumentacja wygenerowane przez LLM, użyte bez zmian |
