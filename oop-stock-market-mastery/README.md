# Object-oriented Python through a paper stock exchange

Start with one HAL stock object. Finish with two desks competing to sell at the same price, a buyer receiving partial fills, and portfolios that balance after every trade.

## Setup

Use Python 3.11 or newer. All lessons run offline with the standard library. Prices, balances and contract examples are invented teaching inputs. No broker account, data download or API key is needed.

```sh
git clone https://github.com/sikukatla-debug/siddharthk-fde.git
cd siddharthk-fde/oop-stock-market-mastery
python 01_classes_and_objects/lesson.py
```

On Windows, `py -3.11` also works in place of `python`. Each module stands alone. Read its first example, predict the output, run it, and try the exercises before opening the solutions.

## Syllabus

| Lesson | Build | You can now… |
|---|---|---|
| [01 · Classes and objects](01_classes_and_objects/README.md) | Order ticket | Separate an object from its class and capture a quote. |
| [02 · Encapsulation and properties](02_encapsulation_and_properties/README.md) | Validated account | Control how values change. |
| [03 · Inheritance](03_inheritance/README.md) | Instrument catalogue | Share behavior through a base class. |
| [04 · Polymorphism and duck typing](04_polymorphism_and_duck_typing/README.md) | Buy-order rules | Call different implementations through one contract. |
| [05 · Abstraction](05_abstraction/README.md) | Replay pipeline | Swap data feeds and brokers. |
| [06 · Composition vs inheritance](06_composition_vs_inheritance/README.md) | Risk-checked holdings | Build a service from smaller objects. |
| [07 · Magic methods](07_magic_dunder_methods/README.md) | Indexable portfolio | Define meaningful Python operators. |
| [08 · SOLID principles](08_solid_principles/README.md) | Replaceable risk rules | Test a pipeline without touching a broker. |
| [09 · Design patterns in trading](09_design_patterns_in_trading/README.md) | Price subscribers | Connect rules, factories and observers. |
| [10 · Capstone mini exchange](10_capstone_mini_exchange/README.md) | Price–time matching engine | Explain every fill and reconcile cash and shares. |

## Capstone architecture

![System architecture](assets/architecture.svg)

```mermaid
flowchart TD
    Feed["Replay feed"] --> Rule["Buy rule"]
    Rule --> Broker["Paper broker"]
    Broker --> Book["HAL order book"]
    Risk["Reservation check"] --> Book
    Book --> Account["Buyer and seller portfolios"]
    Book --> Tape["Trade tape"]
```

```sh
python 10_capstone_mini_exchange/lesson.py
python 10_capstone_mini_exchange/replay.py
python 10_capstone_mini_exchange/test_exchange.py
```

**Final checkpoint.** Explain why a buyer bidding INR 4,210 can pay INR 4,200, why two sellers at the same price fill in arrival order, and where the unused reservation goes. The capstone README walks through all three.
