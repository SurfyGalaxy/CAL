def main():
    from . import parser
    from pathlib import Path
    parser.parse(Path("example.css"))

if __name__ == "__main__":
    main()