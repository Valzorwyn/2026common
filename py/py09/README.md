*This project has been created as part of the 42 curriculum by bajankov.*

# Cosmic Data — Discover Pydantic Models & Validation

## Description

A Python project about validating data with **Pydantic 2.x**. Each exercise adds one
concept:

| Exercise | File | Concept |
|---|---|---|
| ex0 | `ex0/space_station.py` | `BaseModel` + `Field` constraints, type conversion, `ValidationError` |
| ex1 | `ex1/alien_contact.py` | `Enum` fields + `@model_validator(mode="after")` for rules across fields |
| ex2 | `ex2/space_crew.py` | Nested models: `list[CrewMember]` inside `SpaceMission` |

Constraints: Python 3.10+, Pydantic 2.x installed with pip in a virtual environment,
only standard library modules besides it. Every file passes `flake8` and
`mypy --strict`. Only Pydantic v2 syntax is used (`@model_validator`, never the
deprecated `@validator`).

---

## Layout

```
py09/
├── ex0/space_station.py   SpaceStation model + main()
├── ex1/alien_contact.py   ContactType enum, AlienContact model with 4 business rules
└── ex2/space_crew.py      Rank enum, CrewMember, SpaceMission with 4 safety rules
```

---

## Instructions

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pydantic mypy flake8

python ex0/space_station.py
python ex1/alien_contact.py
python ex2/space_crew.py
```

Checks (run inside the venv, so mypy can see pydantic):

```bash
flake8 ex0 ex1 ex2
mypy --strict ex0/space_station.py ex1/alien_contact.py ex2/space_crew.py
```

---

## How it works

### Exercise 0: fields and constraints

`SpaceStation` inherits from `BaseModel`. Each field is a type hint plus an optional
`Field(...)` holding its limits: `min_length`/`max_length` for strings,
`ge`/`le` for numbers. `is_operational` has a plain default (`True`), and
`notes: str | None = Field(default=None, max_length=200)` is optional.

`main()` builds one valid station and one with `crew_size=25`. The second raises
`ValidationError`, and the program prints each error's `"msg"`.

### Exercise 1: rules across fields

`ContactType(str, Enum)` lists the allowed contact types. Pydantic converts the input
`"radio"` into `ContactType.RADIO` and rejects anything else.

Some rules involve more than one field, e.g. "telepathic contact needs at least 3
witnesses". A single `Field` can't express that, so `check_contact` is decorated with
`@model_validator(mode="after")`. It runs once every field has passed its own checks,
raises `ValueError` when a rule is broken, and otherwise returns `self`.

Pydantic prefixes those messages with `"Value error, "`, so `main()` removes the
prefix with `str.removeprefix` before printing.

### Exercise 2: nested models

`SpaceMission.crew` is a `list[CrewMember]` with `Field(min_length=1, max_length=12)`.
On a list, those limits count items. Each dict in the input list is validated
against `CrewMember` and turned into a `CrewMember` object.

`check_mission` checks the whole crew:
- `any(...)` for "at least one Commander or Captain"
- `sum(1 for ...)` to count experienced members (5+ years), compared with
  `len(self.crew) / 2` when the mission lasts more than 365 days
- `all(...)` for "every crew member is active"

---

## Questions and answers

### 1. You pass `"last_maintenance": "2024-01-15T10:30:00"`, a string. What type is `station.last_maintenance` afterwards, and what would happen with `"last tuesday"`?

It is a `datetime.datetime`. Pydantic **converts** compatible input to the declared
type: an ISO 8601 string becomes a `datetime`, `"7"` becomes `7.0` for a `float`.

`"last tuesday"` can't be parsed, so nothing is stored and `ValidationError` is
raised:

```
('last_maintenance',) Input should be a valid datetime or date, invalid character in year
```

Conversion only happens when the meaning is unambiguous. Pydantic doesn't guess.

### 2. Why does `main()` use `SpaceStation.model_validate({...})` instead of `SpaceStation(...)` with keyword arguments?

Both work at runtime. The difference is **mypy**. With keyword arguments, mypy checks
each argument against the field's type hint, and rejects
`last_maintenance="2024-01-15T10:30:00"`:

```
error: Argument "last_maintenance" to "SpaceStation" has incompatible type "str"; expected "datetime"
```

mypy doesn't know Pydantic will convert the string. `model_validate` takes one
dict of raw data, so mypy has nothing to complain about, and Pydantic still does the
conversion. It is also how real input arrives: a dict loaded from JSON, an API or a
CSV row.

### 3. What's the difference between `Field(le=20)` and a check in `@model_validator`? When do you use each?

- **`Field(...)`** limits **one field on its own**: "crew size is at most 20". Pydantic
  checks it while validating that field, and the error's `loc` names the field.
- **`@model_validator`** is for rules that need **several fields together**:
  "*physical* contacts must be *verified*". It runs after the fields are validated,
  and its errors have an empty `loc` `()` because they concern the whole model.

Use `Field` whenever the rule fits one field. It is shorter and gives a more precise
error. Use the model validator only for rules that involve more than one field.

### 4. What does `mode="after"` mean? What could go wrong in the ex1 rules if it ran *before* field validation?

`"after"` means the validator runs **after** every field has passed its own
validation. `self` is then a real `AlienContact`: `contact_type` is a `ContactType`,
`signal_strength` is a `float`, and every value is within its limits.

With `mode="before"`, the validator receives the **raw input** (usually a dict)
before any conversion. In ex1 that means:
- `self.contact_id` doesn't exist yet. You'd have to read `data["contact_id"]`, and
  the key might be missing.
- `contact_type` is still the string `"telepathic"`, so comparing it with
  `ContactType.TELEPATHIC` depends on the input format.
- `signal_strength` could still be the string `"8.5"`, so `> 7` would raise
  `TypeError` instead of a clean validation error.

### 5. Why does the validator have to `return self`?

Pydantic uses **whatever an after-validator returns** as the validated model. Without
`return self` the method returns `None`, and Pydantic doesn't get the model back. The
return value also lets a validator hand back a modified model.

### 6. Someone passes `"contact_type": "smoke signals"`. Does `check_contact` run? Which error does the user see?

**No.** Field validation fails first, and the after-validator only runs when every
field is valid. Even with a contact ID that also breaks the "AC" rule, there is only
one error:

```
('contact_type',) Input should be 'radio', 'visual', 'physical' or 'telepathic'
```

The enum's allowed values are listed in the message automatically.

### 7. In ex2, crew member #2 has `age: 15`. What does the error's `loc` look like? Does `check_mission` run?

```
('crew', 1, 'age') Input should be greater than or equal to 18
```

`loc` is the **path to the failing value**: field `crew`, item at index 1 (the second
member), field `age`. The nested `CrewMember` failed, so the `crew` field failed, so
`SpaceMission` isn't valid and `check_mission` **does not run**. In the test, an
invalid `mission_id` produced no second error.

That answers the subject's "Think About": a nested model error rejects the whole
parent, and the error path tells you exactly which item failed.

### 8. Why is the 50% rule `experienced < len(crew) / 2` and not `// 2`?

`//` rounds down. That makes the threshold too low for odd crew sizes:

| Crew | Experienced | Share | `exp < crew / 2` | `exp < crew // 2` |
|---|---|---|---|---|
| 3 | 1 | 33% | `1 < 1.5` → rejected ✓ | `1 < 1` → passes ✗ |
| 5 | 2 | 40% | `2 < 2.5` → rejected ✓ | `2 < 2` → passes ✗ |

With `/`, the comparison is exact: a mission passes only when at least half the crew
is experienced.

### 9. `notes: str | None = Field(default=None, max_length=200)`: what do `str | None` and `default=None` each do? What if you leave out `default=None`?

They control two different things:
- **`str | None`** is about the **type**: `None` is an allowed value.
- **`default=None`** is about whether the field is **required**: if the input doesn't
  include `notes`, Pydantic uses `None`.

Without `default=None`, the field still accepts `None` but becomes **required**.
Leaving it out of the input fails with `Field required`, so you'd have to pass
`"notes": None` explicitly.

`max_length=200` only applies when the value is a string.

### 10. Why `class ContactType(str, Enum)` and not just `Enum`? What does `.value` give you?

Inheriting from `str` makes each member **also a string**:
- `ContactType.RADIO == "radio"` is `True`. With a plain `Enum` it is `False`.
- The standard library's `json.dumps(ContactType.RADIO)` gives `"radio"`. A plain
  `Enum` member raises `TypeError: Object of type ... is not JSON serializable`.

Pydantic itself handles both kinds the same way: it accepts `"radio"` as input and
writes `"radio"` in `model_dump_json()`. The `str` mixin matters for code outside
Pydantic that works with the values.

`.value` gives the underlying string. An f-string of the member itself prints the
enum's name instead:

```
f"{ContactType.RADIO}"    -> ContactType.RADIO
ContactType.RADIO.value   -> radio
```

That's why `main()` prints `contact.contact_type.value` to get `Type: radio`.

---

## Resources

- [Pydantic — Models](https://docs.pydantic.dev/latest/concepts/models/)
- [Pydantic — Fields](https://docs.pydantic.dev/latest/concepts/fields/)
- [Pydantic — Validators](https://docs.pydantic.dev/latest/concepts/validators/)
- [Pydantic — Errors](https://docs.pydantic.dev/latest/errors/errors/)
- [`enum` — Support for enumerations](https://docs.python.org/3/library/enum.html)
- [`venv` — Creation of virtual environments](https://docs.python.org/3/library/venv.html)

AI (Claude) was used as a tutor for concept demonstrations (`Field` constraints,
type conversion, `@model_validator`, nested models), code review against
`flake8`/`mypy`, writing the `main()` functions and this README.
