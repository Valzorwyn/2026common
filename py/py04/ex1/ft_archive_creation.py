import sys
from typing import IO


def transform(string: str) -> str:
    arch: str = ""
    for c in string:
        if c == '\n':
            arch += "#\n"
        else:
            arch += c
    if not string:
        return arch
    if string[-1] != '\n':
        arch += "#"
    return arch


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <file>")
        return
    file = sys.argv[1]
    print("=== Cyber Archives Recovery & Preservation ===")
    print(f"Accessing file {file!r}")
    try:
        fragment: IO[str] = open(file)
    except OSError as e:
        print(f"Error opening file {file!r}: {e}")
        return
    print("---")
    str_frag: str = fragment.read()
    print(str_frag)
    print("---")
    fragment.close()
    print(f"File {file!r} closed.")
    print("Transform data:")
    arch = transform(str_frag)
    if not arch:
        print("Nothing to transform/save")
        return
    print("---")
    print(arch)
    print("---")
    savefile = input("Enter new file name (or empty): ")
    if not savefile:
        print("Not saving data.")
        return
    print(f"Saving data to {savefile!r}")
    try:
        save: IO[str] = open(savefile, "w")
    except OSError as e:
        print(f"Error opening file {savefile!r}: {e}")
        return
    save.write(arch)
    save.close()
    print(f"Data saved in file {savefile!r}")


if __name__ == "__main__":
    main()
