import sys
from typing import IO


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: ft_ancient_text.py <file>")
        return
    file = sys.argv[1]
    print("=== Cyber Archives Recovery ===")
    print(f"Accessing file {file!r}")
    try:
        fragment: IO[str] = open(file)
    except OSError as e:
        print(f"Error opening file {file!r}: {e}")
    else:
        print("---")
        print(fragment.read())
        print("---")
        fragment.close()
        print(f"File {file!r} closed.")


if __name__ == "__main__":
    main()
