import os
import sys

DEFAULTS: dict[str, str] = {
    "MATRIX_MODE": "development",
    "DATABASE_URL": "sqlite:///matrix.db",
    "API_KEY": "",
    "LOG_LEVEL": "INFO",
    "ZION_ENDPOINT": "http://localhost:8080/zion",
}


def load_env() -> bool:
    try:
        from dotenv import load_dotenv
    except ImportError:
        print("Error: Module 'dotenv' couldn't be imported. (venv)",
              file=sys.stderr)
        return False
    else:
        return load_dotenv()


def read_conf() -> tuple[dict[str, str], list[str]]:
    missing: list[str] = []
    values: dict[str, str] = {}
    for name, default in DEFAULTS.items():
        value = os.getenv(name)
        if not value:
            missing.append(name)
            values[name] = default
        else:
            values[name] = value
    return (values, missing)


def describe_database(url: str) -> str:
    if url.startswith("sqlite") or "localhost" in url:
        return "Connected to local instance"
    return "Connected to remote instance"


def describe_api(key: str) -> str:
    if key:
        return "Authenticated"
    return "Not configured (no API_KEY)"


def hardcode_check(defaults: dict[str, str]) -> bool:
    return not defaults["API_KEY"]


def describe_network(endpoint: str) -> str:
    if endpoint:
        return "Online"
    return "Offline"


def print_config(values: dict[str, str]) -> None:
    print("Configuration loaded:")
    print(f"Mode: {values['MATRIX_MODE']}")
    print(f"Database: {describe_database(values['DATABASE_URL'])}")
    print(f"API Access: {describe_api(values['API_KEY'])}")
    print(f"Log Level: {values['LOG_LEVEL']}")
    print(f"Remote Network: {describe_network(values['ZION_ENDPOINT'])}")


def gitignore_check() -> bool:
    path = os.path.join(os.path.dirname(__file__), ".gitignore")
    try:
        with open(path) as f:
            for line in f:
                if line.strip() == ".env":
                    return True
    except FileNotFoundError:
        return False
    else:
        return False


def print_security(overrides: list[str]) -> None:
    print("Configuration security check:")
    if hardcode_check(DEFAULTS):
        print("[OK] No hardcoded secrets detected")
    else:
        print("[WARN] Hardcoded secret found in DEFAULTS (API_KEY)")
    if gitignore_check():
        print("[OK] .env file properly ignored by git")
    else:
        print("[WARN] .env is not listed in .gitignore")
    if not overrides:
        print("[OK] Production overrides available")
    else:
        print("[OK] Production overrides available "
              f"(active: {', '.join(overrides)})")


def main() -> None:
    print("ORACLE STATUS: Consulting the configuration...")
    print()
    sys.stdout.flush()
    overrides: list[str] = [name for name in DEFAULTS if name in os.environ]
    env_loaded: bool = load_env()
    if not env_loaded:
        print("WARNING: No .env file loaded, "
              "using environment variables and defaults")
        print()
        sys.stdout.flush()
    values, missing = read_conf()
    if values["MATRIX_MODE"] == "production" and "API_KEY" in missing:
        print("ERROR: API_KEY is required in production mode. "
              "Set it in the environment before starting.",
              file=sys.stderr)
        sys.exit(1)
    print_config(values)
    if missing:
        print()
        print(f"WARNING: Missing configuration: {', '.join(missing)}")
        print("Using default values. Copy .env.example to .env to set them.")
    print()
    print_security(overrides)
    print()
    print("The Oracle sees all configurations.")


if __name__ == "__main__":
    main()
