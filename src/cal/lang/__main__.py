import argparse
from pathlib import Path
from . import runtime

def main(file: str | Path | None = None):
    parser = argparse.ArgumentParser(
        description="Run the runtime computer on a target file."
    )
    parser.add_argument(
        "file",
        type=Path,
        help="Path to the input file",
    )

    args = parser.parse_args([str(file)] if file is not None else None)

    if not args.file.is_file():
        parser.error(f"File not found: {args.file}")

    e = runtime.computer(str(args.file))
    while True:
        e.step()


if __name__ == "__main__":
    main()

