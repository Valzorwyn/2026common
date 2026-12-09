*This project has been created as part of the 42 curriculum by bajankov.*

# The Codex — Packages, Environments and the Alchemist's Toolchain

## Description

A Python project about everything *around* the code: isolating a project in a
virtual environment, declaring dependencies with pip and Poetry, keeping secrets
in environment variables, and controlling what packages expose and how modules
import each other, including what makes a circular import explode.

| Exercise | Topic | Files |
|---|---|---|
| ex0 — The Sealed Laboratory | virtual environments, pip vs Poetry | `ex0/` |
| ex1 — The Oracle | configuration via environment variables and `.env` | `ex1/` |
| ex2 — The Alembic | `import`, package interface through `__init__.py` | `elements.py`, `alchemy/`, `ft_alembic_*.py` |
| ex3 — Distillation and Transmutation | nested imports, absolute vs relative | `alchemy/potions.py`, `alchemy/transmutation/`, `ft_distillation_0.py`, `ft_transmutation_0.py` |
| ex4 — Avoid the Explosion | circular dependencies | `alchemy/grimoire/`, `ft_kaboom_*.py` |

Python 3.10+. All code passes `flake8` and is fully type-annotated for `mypy`.
`sys.path` is never modified.

---

## Layout

```
py05bis/
├── ex0/
│   ├── construct.py          detects venv vs global environment
│   ├── loading.py            reports installed reagents (pandas, numpy)
│   ├── requirements.txt      pip dependency declaration
│   ├── pyproject.toml        Poetry dependency declaration
│   └── poetry.lock           Poetry's pinned resolution
├── ex1/
│   ├── oracle.py             configuration loader
│   ├── requirements.txt      python-dotenv
│   ├── .env.example          template to copy to .env
│   └── .gitignore            keeps .env out of git
├── elements.py               create_fire, create_water         (outside the package)
├── alchemy/
│   ├── __init__.py           exposes create_air only
│   ├── elements.py           create_earth, create_air
│   ├── potions.py            healing_potion, strength_potion
│   ├── transmutation/
│   │   ├── __init__.py
│   │   └── recipes.py        lead_to_gold (absolute + relative imports)
│   └── grimoire/
│       ├── __init__.py       exposes light_spell_record
│       ├── light_spellbook.py  ┐ mutual dependency, resolved
│       ├── light_validator.py  ┘ (lazy import inside the function)
│       ├── dark_spellbook.py   ┐ mutual dependency, naive top-level imports
│       └── dark_validator.py   ┘ (explodes on purpose)
└── ft_alembic_0.py, ft_alembic_1.py, ft_distillation_0.py,
    ft_transmutation_0.py, ft_kaboom_0.py, ft_kaboom_1.py
```

---

## Instructions

Run everything from this directory.

### ex0 — environments and reagents

```bash
python3 ex0/construct.py                 # outside a venv: instructions
python3 -m venv lab_env
source lab_env/bin/activate
python3 ex0/construct.py                 # inside: venv details + package paths

python3 ex0/loading.py                   # missing reagents + install commands
pip install -r ex0/requirements.txt
python3 ex0/loading.py                   # versions listed

poetry -C ex0 install                    # same reagents, through Poetry
poetry -C ex0 run python loading.py
```

The venv is never committed: create a fresh one at any time with the commands above.

### ex1 — the Oracle

```bash
pip install -r ex1/requirements.txt
python3 ex1/oracle.py                                  # defaults + warnings
cp ex1/.env.example ex1/.env                           # then edit the values
python3 ex1/oracle.py                                  # loaded from .env
MATRIX_MODE=production API_KEY=secret123 python3 ex1/oracle.py   # env overrides .env
MATRIX_MODE=production python3 ex1/oracle.py           # refuses to start: no API_KEY
```

Variables: `MATRIX_MODE`, `DATABASE_URL`, `API_KEY`, `LOG_LEVEL`, `ZION_ENDPOINT`.
Real environment variables win over `.env` (`load_dotenv` doesn't override by
default). In production mode a missing `API_KEY` stops the program with a clear
error instead of silently running unauthenticated.

### ex2–ex4 — imports

```bash
python3 ft_alembic_0.py
python3 ft_alembic_1.py          # AttributeError on purpose
python3 ft_distillation_0.py
python3 ft_transmutation_0.py
python3 ft_kaboom_0.py
python3 ft_kaboom_1.py           # circular ImportError on purpose
```

### Checks

```bash
flake8 --exclude=.venv .
python3 -m mypy *.py alchemy ex0 ex1
```

`ft_alembic_1.py` gives one mypy error (`Module has no attribute "create_earth"`).
That's on purpose: it's the point of the exercise. `ex1/oracle.py` needs
`python-dotenv` installed for mypy to find its types (run mypy from the venv, or
pass `--python-executable`).

---

## How it works

- **ex2**: `alchemy/__init__.py` imports `create_air` from `.elements` and lists it in
  `__all__`. `import alchemy` therefore gives you `alchemy.create_air`, but not
  `alchemy.create_earth`.
- **ex3**: `potions.py` reaches two elements inside the package (`from .elements import …`)
  and two outside it (`from elements import …`, an absolute import of the root module).
  `recipes.py` uses both forms: `import elements` (absolute) and
  `from ..elements import …` / `from ..potions import …` (relative, one level up).
- **ex4**: both grimoire pairs need each other. The light validator imports the
  spellbook **inside** `validate_ingredients`, so the import only runs when the
  function is called, after both modules have finished loading. The dark pair imports
  each other's names **at the top**, and fails while loading.

---

## Questions and answers

### What does a virtual environment actually isolate, and what doesn't it?

**It isolates the installed packages.** A venv has its own `site-packages` directory,
its own `pip`, and its own `bin/` scripts, so anything installed into it is invisible to
other projects and to the system. `construct.py` shows this: inside the venv, the
reagent path points into `lab_env/lib/.../site-packages`, separate from the global
locations.

**It doesn't isolate:**
- **The Python interpreter itself.** The venv's `python` is a link to the base
  installation, so it shares the same version and standard library. Upgrading or
  removing the system Python breaks the venv.
- **System libraries and tools** that packages call into, such as C libraries.
- **Environment variables, files, the network and other processes.** Code in a venv
  can read and write everything your user can.

A venv is a dependency boundary, not a security sandbox.

### Why would you ever choose Poetry over a plain `requirements.txt`?

**For reproducibility.** `requirements.txt` with ranges like `pandas>=2.2.3` is
resolved again at every install, so two installs a month apart can get different
versions, including different transitive dependencies you never listed. Poetry
resolves the whole tree once and writes the exact versions and hashes to
`poetry.lock`. Every `poetry install` then reproduces the same environment until
you deliberately run `poetry update`.

Poetry also manages the venv for you, separates dev and runtime dependencies, and
keeps everything in the standard `pyproject.toml`. A plain `requirements.txt` is
still fine for small scripts, or when the deployment tooling expects it.

### Why is an environment variable a better place for a secret than a constant in your source code? What is still not safe about it?

**Better:** the secret never enters the source code, so it never ends up in git
history. Removing a committed secret later doesn't help, because it stays in old
commits and in every clone. Each environment (dev, staging, production) can use a
different value without changing code, and a leaked key can be rotated without a
deploy. `.env` is in `.gitignore` so the local development copy doesn't get
committed by accident either.

**Still not safe:**
- Environment variables are **inherited by every child process** the program starts.
- Other processes running as the same user can read them (`/proc/<pid>/environ`).
- They often leak into **logs, crash reports, error pages and CI output** when someone
  prints the environment while debugging.
- The `.env` file sits on disk **in plain text**.

For production, a dedicated secret manager (Vault, a cloud KMS, Docker/Kubernetes
secrets) is safer.

### `alchemy/elements.py` defines `create_earth`, yet `ft_alembic_1.py` cannot reach it through `import alchemy`. Nothing was hidden. So what did `__init__.py` change?

**It defined the package's namespace.** `import alchemy` runs `alchemy/__init__.py`
and gives you a module object whose attributes are exactly the names that file
defines or imports. `__init__.py` imports `create_air` and nothing else, so
`alchemy.create_air` exists and `alchemy.create_earth` doesn't. `__all__` also
fixes what `from alchemy import *` brings in, and tells linters the import is a
deliberate re-export.

Nothing is private: `alchemy.elements.create_earth` and
`from alchemy.elements import create_earth` both still work. `__init__.py` only
controls the **public interface**: what the package presents at its front door.

### When should you use an absolute import, and when a relative one?

- **Absolute** (`import elements`, `from alchemy.potions import …`): in scripts and
  top-level code, and for anything **outside** the current package. `potions.py` can
  only reach the root `elements.py` absolutely. A relative import can't climb above
  the top-level package. Absolute imports are also unambiguous to read.
- **Relative** (`from .elements import …`, `from ..potions import …`): **inside** a
  package, to reach sibling modules. They keep working if the package is renamed or
  moved, and make it obvious that the dependency is internal. They only work in
  modules that are part of a package. A file run directly as a script has no
  package, so relative imports fail there.

### Both grimoires describe two files that need each other. Why does only one of them explode?

**Because of when each import runs.** Python executes a module from top to bottom, and
registers it in `sys.modules` **before** it has finished running.

**Dark (explodes):**
1. `ft_kaboom_1.py` imports `dark_spellbook`. Its first line imports `dark_validator`.
2. `dark_validator`'s first line does `from .dark_spellbook import dark_spell_allowed_ingredients`.
3. `dark_spellbook` is already in `sys.modules`, but it's only *partially initialized*: it
   stopped on its first line, so `dark_spell_allowed_ingredients` hasn't been defined yet.
4. → `ImportError: cannot import name ... from partially initialized module`.

**Light (survives):** `light_validator` imports `light_spellbook` **inside**
`validate_ingredients`. Loading the modules creates no cycle. By the time the
function is first called, both modules are fully loaded, and the import just reads
from `sys.modules`. The two files still need each other: the only change is *when*
the import happens. That's the "one design decision, not one line of syntax".

**Alternatives** to the lazy import:
- **Break the cycle (the cleanest fix):** move the allowed-ingredients list into a
  third module that both files import. The dependency then goes one way only.
- **Pass the data in:** let the spellbook call
  `validate_ingredients(ingredients, allowed)`, so the validator doesn't need to
  import the spellbook at all.
- **Import the module, not the name:** `from . import light_spellbook` and use
  `light_spellbook.light_spell_allowed_ingredients()` inside the function. The
  attribute is only looked up at call time, when it exists.
- **Import at the bottom of the file:** this works, but it's fragile and against PEP 8.

---

## Resources

- [`venv` — Creation of virtual environments](https://docs.python.org/3/library/venv.html)
- [pip requirements files](https://pip.pypa.io/en/stable/reference/requirements-file-format/)
- [Poetry — basic usage and `poetry.lock`](https://python-poetry.org/docs/basic-usage/)
- [python-dotenv](https://pypi.org/project/python-dotenv/)
- [The import system](https://docs.python.org/3/reference/import.html)
- [Packages and `__init__.py`](https://docs.python.org/3/tutorial/modules.html#packages)
- [PEP 8 — Imports](https://peps.python.org/pep-0008/#imports)

AI (Claude) was used to review the project against the subject, `flake8` and `mypy`,
and to write this README.
