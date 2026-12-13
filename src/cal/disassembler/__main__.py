import argparse
from pathlib import Path

from . import disassembler


def main(file: str | Path | None = None, output: str | Path | None = None):
    parser = argparse.ArgumentParser(
        description="Disassemble CAL machine code into CAL assembly"
    )
    parser.add_argument(
        "file",
        type=Path,
        help="Path to the input file",
    )
    parser.add_argument(
        "output",
        type=Path,
        help="Path for the output file",
    )

    cli_args = [str(file), str(output)] if file is not None and output is not None else None
    args = parser.parse_args(cli_args)

    if not args.file.is_file():
        parser.error(f"File not found: {args.file}")

    disassembler.disassemble(args.file, args.output)


if __name__ == "__main__":
    main()
