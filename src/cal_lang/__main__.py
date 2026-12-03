import argparse
from pathlib import Path
from . import runtime

def main():
    parser = argparse.ArgumentParser(
        description="Run the runtime computer on a target file."
    )
    parser.add_argument(
        "file",
        type=Path,
        help="Path to the input file",
    )
    args = parser.parse_args()

    if not args.file.is_file():
        parser.error(f"File not found: {args.file}")

    e = runtime.computer(str(args.file))
    while True:
        e.step()

if __name__ == "__main__":
    main()
