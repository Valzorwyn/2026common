import importlib

REAGENTS: dict[str, str] = {
    "pandas": "Data manipulation ready",
    "numpy": "Numerical computation ready"
}


def main() -> None:
    print("REAGENT STATUS: Loading reagents...")
    print()
    print("Checking dependencies:")
    print()
    missing: list[str] = []
    for reagent, info in REAGENTS.items():
        try:
            mod = importlib.import_module(reagent)
        except ImportError:
            missing.append(reagent)
            print(f"[MISSING] {reagent}")
        else:
            print(f"[OK] {reagent} ({mod.__version__}) - {info}")
    print()
    print("pip vs Poetry:\n"
          "  requirements.txt declares what to install; "
          "pip resolves it at install time.\n"
          "  pyproject.toml declares the same constraints, "
          "and Poetry pins the resolved\n"
          "  versions in poetry.lock so every install is identical.\n")

    if missing:
        print(f"Missing reagents: {', '.join(missing)}")
        print()
        print("Install with pip:\n"
              "  pip install -r ex0/requirements.txt\n"
              "  python3 ex0/loading.py")
        print()
        print("Install with Poetry:\n"
              "  poetry -C ex0 install\n"
              "  poetry -C ex0 run python loading.py")
    else:
        print("All reagents present and accounted for.")


if __name__ == "__main__":
    main()
