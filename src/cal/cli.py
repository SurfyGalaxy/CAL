import argparse
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(
        prog="cal-lang",
        description="Assemble and run your CAL programs"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    assembler = subparsers.add_parser("assemble", help="Assemble CAL assembly into CAL machine code")
    assembler.add_argument(
        "file",
        help="Input CAL assembly",
        type=Path)
    assembler.add_argument("output",
        help="Name of outputted CAL machine code file",
        type=Path)

    runner = subparsers.add_parser("run", help="Run CAL machine code")
    runner.add_argument("file",
        help="File to run",
        type=Path)

    args = parser.parse_args()

    if args.command == "assemble":
        print(f"Assembling '{args.file}' -> '{args.output}'")
        from .assembler.__main__ import main
        main(args.file, args.output)
    elif args.command == "run":
        print(f"Running '{args.file}'")
        from .lang.__main__ import main
        main(args.file)

if __name__ == "__main__":
    main()