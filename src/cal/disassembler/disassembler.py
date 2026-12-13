from pathlib import Path

def disassemble(file, output):
    from ..common import parser
    program = parser.parse(file)
