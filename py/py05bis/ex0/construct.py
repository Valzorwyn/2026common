import sys
import os
import site


def env_open() -> None:
    print("LABORATORY STATUS: You are working in the open")
    print()
    print(f"Current Python: {sys.executable}\n"
          f"Virtual Environment: None detected")
    print()
    print("WARNING: You are in the global environment!\n"
          "Every reagent you install here leaks into the whole system.")
    print()
    print("To seal the laboratory, run:\n"
          "python3 -m venv lab_env\n"
          "source lab_env/bin/activate # On Unix\n"
          "lab_env\\Scripts\\activate # On Windows")
    print()
    print("Then run this program again.")


def env_seal() -> None:
    print("LABORATORY STATUS: The laboratory is sealed")
    print()
    print(f"Current Python: {sys.executable}\n"
          f"Virtual Environment: {os.path.basename(sys.prefix)}\n"
          f"Environment Path: {sys.prefix}")
    print()
    print("SUCCESS: You are working in an isolated environment!\n"
          "Safe to install reagents without affecting\n"
          "the global system.")
    print()
    print(f"Reagent installation path:\n"
          f"{site.getsitepackages()[0]}")
    print()
    print("Global reagent locations (untouched):")
    for path in site.getsitepackages([sys.base_prefix]):
        print(path)


def main() -> None:
    if sys.prefix == sys.base_prefix:
        env_open()
    else:
        env_seal()


if __name__ == "__main__":
    main()
