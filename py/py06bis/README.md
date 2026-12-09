*This project has been created as part of the 42 curriculum by bajankov.*

# Code Nexus — Abstract Architecture, from Data Streams to Battle Strategies

## Description

A Python project about building systems on **abstract base classes** (`abc.ABC`) and
letting polymorphism, not `if`/`elif` chains, decide behaviour. It moves from a data
processing pipeline (exercises 0–2) to a creature combat sandbox (exercises 3–4), and
introduces three design patterns along the way:

| Pattern | Where | Question it answers |
|---|---|---|
| **Abstract factory** | `ex3/factory.py` | Who creates the objects, without the caller knowing the concrete class? |
| **Capability** | `ex3/capability.py` | How do you give *some* types an ability without forcing it onto all of them? |
| **Abstract strategy** | `ex4/strategy.py` | Where does "how does this entity fight" get decided, so the caller doesn't have to? |

Constraints: Python 3.10+, only builtins, standard types, `typing` and `abc`.
Every file passes `flake8`. Everything except `data_processor.py` passes
`mypy --strict`. That file deliberately passes a `str` to `NumericProcessor.ingest`
to demonstrate the `ValueError`, which mypy reports as an `arg-type` error. The
subject requires this test and says the mypy warning is expected.

---

## Layout

```
py06bis/
├── data_processor.py   ex0  abstract DataProcessor + Numeric/Text/Log processors
├── data_stream.py      ex1  DataStream routes mixed data to registered processors
├── data_pipeline.py    ex2  adds export plugins (CSV, JSON) via a Protocol
├── ex3/                ex3  package: creatures, capability, factories
│   ├── __init__.py          public interface (factories + abstract types only)
│   ├── creature.py          Creature (abstract), Flameling, Pyrodon, Shiftling, Morphagon
│   ├── capability.py        TransformCapability (abstract, NOT a Creature)
│   └── factory.py           CreatureFactory (abstract), FlameFactory, TransformCreatureFactory
├── battle.py           ex3  tests the factory interface
├── capacitor.py        ex3  tests the transform capability
├── ex4/                ex4  package: strategies
│   ├── __init__.py          public interface
│   ├── strategy.py          BattleStrategy (abstract), NormalStrategy, AggressiveStrategy
│   └── exception.py         InvalidAction
└── tournament.py       ex4  every opponent fights every other once, using its strategy
```

`ex3` exports only `Creature`, `TransformCapability`, `CreatureFactory`, `FlameFactory`
and `TransformCreatureFactory`. The concrete creatures are never exported: callers get
them only through a factory. `ex4` imports from `ex3`'s public interface, never from
its internal modules.

---

## Instructions

Run every script from this directory, so `ex3` and `ex4` are importable as packages:

```bash
python3 data_processor.py
python3 data_stream.py
python3 data_pipeline.py
python3 battle.py
python3 capacitor.py
python3 tournament.py
```

Checks:

```bash
flake8 .
python3 -m mypy --strict *.py ex3 ex4
```

---

## How it works

### Exercises 0–2: the data pipeline

`DataProcessor` defines the interface (`validate`, `ingest`, `output`). Each concrete
processor decides which data it accepts. `DataStream` doesn't know the processor
types: it asks each registered processor `validate(element)` and hands the element
to the first one that says yes. Export targets are described by the `ExportPlugin`
`Protocol`, so any class with a matching `process_output` method qualifies, with no
inheritance needed.

### Exercise 3: factories and capabilities

- **`Creature`** stores a name and a type, provides `describe()`, and leaves `attack()`
  abstract.
- **`TransformCapability`** is a separate abstract class with `transform()` and
  `revert()` and a `transformed` flag. It deliberately does **not** inherit from
  `Creature`. If `transform`/`revert` lived on `Creature`, every creature (Flameling,
  Pyrodon, …) would have to implement an ability it doesn't have, either faking it or
  raising errors, and `isinstance(x, TransformCapability)` could no longer tell
  transformers apart from everyone else.
- **`Shiftling`** and **`Morphagon`** inherit from both. Both parents' `__init__` run
  through **cooperative `super()`**: every `__init__` calls `super().__init__()`, so
  construction follows the MRO
  `Shiftling → Creature → TransformCapability → ABC → object`.
- **`CreatureFactory`** declares `create_base()` / `create_evolved()` returning
  `Creature`. Callers depend only on that abstract return type.

### Exercise 4: strategies

`BattleStrategy` declares `is_valid(creature) -> bool` and `act(creature) -> list[str]`,
and stores a display name. `NormalStrategy` accepts any creature and attacks.
`AggressiveStrategy` accepts only creatures with `TransformCapability` (checked with
`isinstance`, never the concrete class), and runs transform → attack → revert.
Calling `act` with an unsuitable creature raises `InvalidAction`.

`tournament.battle()` never checks what kind of creature it has: it calls
`strategy.act(creature)`. **The decision of how to fight moved out of the battle code
and into the strategy objects.** That's what makes the system easy to extend.

---

## How to extend (upscaling)

The rule throughout: **add a new class, register or export it, and leave the code
that uses it alone.**

### A new strategy

1. In `ex4/strategy.py`, subclass `BattleStrategy`:
   - `__init__` takes no arguments and passes a fixed display name to `super().__init__`
   - `is_valid` decides which creatures fit, by checking a **capability** with
     `isinstance`, or returning `True` if any creature fits
   - `act` returns the lines to print. If it needs a capability, guard with the same
     `isinstance` check and raise `InvalidAction` (this also lets mypy accept calls
     to the capability's methods)
2. Add it to `ex4/__init__.py`: the import and `__all__`.
3. Use it in `tournament.py`'s main block.

`battle()`, `BattleStrategy`, the other strategies and all of `ex3` stay unchanged.

```python
class BerserkStrategy(BattleStrategy):
    def __init__(self) -> None:
        super().__init__("Berserk")

    def act(self, creature: Creature) -> list[str]:
        return [creature.attack(), creature.attack()]

    def is_valid(self, creature: Creature) -> bool:
        return True
```

### A new creature family

1. In `ex3/creature.py`, add the base and evolved creatures: subclass `Creature`,
   `__init__` takes no arguments and passes a fixed name and type, and implement
   `attack`.
2. In `ex3/factory.py`, add a factory subclassing `CreatureFactory` that returns
   **instances** of the two creatures, typed `-> Creature`.
3. Export only the **factory** from `ex3/__init__.py`. Never export the creatures.

Every existing strategy, `battle.py` and `tournament.py` work with the new family
immediately.

### A new capability

1. In a new `ex3/<name>.py`, create an abstract class inheriting from `ABC` only
   (**not** `Creature`), with its abstract methods and any state, set in an
   `__init__` that calls `super().__init__()`.
2. Make creatures inherit from `Creature` **first**, then the capability, so
   `Creature` receives the name/type arguments. Each concrete creature makes one
   `super().__init__(name, type)` call.
3. Add a factory for them, and export the factory plus the capability class.
4. Add a strategy in `ex4` whose `is_valid`/`act` check `isinstance(creature, <Capability>)`.

### A new data processor or export target (ex0–2)

- **Processor:** subclass `DataProcessor`, implement `validate` and `ingest`, and
  register an instance with `DataStream.register_processor`. `DataStream` routes to
  it automatically.
- **Export plugin:** write any class with
  `process_output(self, data: list[tuple[int, str]]) -> None`. It matches the
  `ExportPlugin` protocol without inheriting from anything.

### Conventions to keep while extending

- Type every parameter and return value. `mypy --strict` must stay clean.
- Abstract method bodies are `pass`. Concrete ones must return their declared type.
- Subclass constructors don't take parameters they would ignore.
- One name per line in multi-line imports, with trailing commas, so adding a name is
  a one-line diff. In `__all__`, one line per import group, in the same order as
  the imports.

---

## Questions and answers

### How does polymorphism let `DataStream` handle different data types without knowing their implementations? What are the benefits?

`DataStream` only ever calls the methods declared on `DataProcessor`: `validate`,
`ingest`, `output`. Each processor overrides them, and Python picks the right
override **at runtime** based on the object's actual class. When `DataStream` asks
each registered processor `validate(element)`, the `NumericProcessor` answers for
numbers and the `TextProcessor` for strings, without `DataStream` containing a
single `isinstance` check or knowing those classes exist.

Benefits:
- **Adding a data type never touches `DataStream`.** Write a new processor and
  register it. The routing code is closed to modification but open to extension.
- **Each processor's logic lives in one place** and can be tested on its own.
- **Processors can be mixed, reordered or replaced** at runtime through
  `register_processor`.

### `DataProcessor` is an ABC and `ExportPlugin` is a Protocol. Both constrain what a class must provide. What is the actual difference, and why does a plugin system want the second one?

- **ABC: nominal typing.** A class counts as a `DataProcessor` only if it **inherits**
  from it. It's enforced at runtime (you can't instantiate a subclass that misses an
  abstract method), and the base class can share real code, like `output()`.
- **Protocol: structural typing.** A class counts as an `ExportPlugin` if it **has**
  a matching `process_output` method, whatever it inherits from. `CSVExportPlugin`
  and `JSONExportPlugin` don't inherit from anything. mypy checks the match
  statically. At runtime it's plain duck typing.

A plugin system wants the Protocol because **plugins are written by other people.**
They shouldn't have to import your base class or fit into your class hierarchy just
to be compatible. Any object with the right method fits, including classes from
third-party libraries you can't modify. The core stays decoupled from its plugins,
and mypy still catches a plugin with the wrong signature.

### What would break, or become impossible, if `transform` and `revert` were on the `Creature` base class? (ex3)

- **Every creature would be forced to implement them**, including Flameling and
  Pyrodon, which can't transform. They would have to fake it (do nothing, return a
  misleading message) or raise an error, so the interface would make promises the
  objects can't keep.
- **You could no longer ask "can this creature transform?"**
  `isinstance(creature, TransformCapability)` would always be true, so
  `AggressiveStrategy.is_valid` couldn't tell the two kinds of creature apart.
- **Abilities couldn't be combined freely.** With capabilities as separate classes,
  a creature picks exactly the abilities it has (`Creature` + any capabilities).
  Putting every ability on the base class turns `Creature` into a growing list of
  methods that most creatures don't support.

### The tournament code never checks which family an entity belongs to, yet each one fights differently. Where did that decision move to, and what does that buy you when a new capability is added? (ex4)

**It moved into the strategy objects.** Each opponent is paired with a
`BattleStrategy`, and `battle()` just calls `strategy.act(creature)`. The strategy
knows which capability it needs (`is_valid`) and how to use it (`act`). The tournament
only knows the abstract interface.

**What that buys you:** a new capability means a new capability class, creatures and
a factory in `ex3`, plus **one new strategy** in `ex4`. `battle()`, the existing
strategies and the existing creatures don't change. Each new behaviour is a new
class, not another `if/elif` branch in battle code that has to know about every
capability.

---

## Resources

- [`abc` — Abstract Base Classes](https://docs.python.org/3/library/abc.html)
- [`super()` and the MRO](https://docs.python.org/3/library/functions.html#super)
- [The Python 2.3 Method Resolution Order](https://docs.python.org/3/howto/mro.html)
- [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)
- [PEP 8 — Style Guide](https://peps.python.org/pep-0008/)

AI (Claude) was used as a tutor for concept explanations (MRO, cooperative `super()`,
abstract factory/strategy patterns, type narrowing with `isinstance`), code review
against `flake8`/`mypy --strict`, restructuring the `ex3` package into files, and
writing `battle.py`, `capacitor.py`, `tournament.py` and this README.
