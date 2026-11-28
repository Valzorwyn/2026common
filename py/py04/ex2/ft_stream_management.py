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
        sys.stdout.flush()
        print(f"[STDERR] Error opening file {file!r}: {e}",
              file=sys.stderr)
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
    sys.stdout.write("Enter new file name (or empty): ")
    sys.stdout.flush()
    savefile = sys.stdin.readline()
    if savefile and savefile[-1] == '\n':
        savefile = savefile[:-1]
    if not savefile:
        print("Not saving data.")
        return
    print(f"Saving data to {savefile!r}")
    try:
        save: IO[str] = open(savefile, "w")
    except OSError as e:
        sys.stdout.flush()
        print(f"[STDERR] Error opening file {savefile!r}: {e}",
              file=sys.stderr)
        print("Data not saved.")
        return
    save.write(arch)
    save.close()
    print(f"Data saved in file {savefile!r}")


if __name__ == "__main__":
    main()
