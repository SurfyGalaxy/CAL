from dotenv import dotenv_values
from pathlib import Path

class Linker:
    def __init__(self, dest_blocks, dest_lines: int):
        self.modules = {}
        self.dest_blocks = dest_blocks
        self.dest_lines = dest_lines

    def link(self, file: Path) -> tuple[str, int] | bool:
        if file.stem in self.modules:
            print(f"Linker: {file.stem} already included")
            return False
        lines = sorted(dotenv_values(file).items(), key=lambda item: int(item[0]))
        new = ""
        self.modules[file.stem] = self.dest_blocks
        module_blocks = 1
        for line in lines:
            if 'J' in line[1] or line[1] == "CALL":
                expression = line[1].split(" ")
                expression = f"{expression[0]} {(int(expression[1][:-1], 16) + self.dest_blocks):02X}, {expression[2]}"
                line = (line[0], expression)
            if line[1] == "BLOCK":
                module_blocks += 1
            new = f"{new}\n{int(line[0]) + self.dest_lines}=\"{line[1]}\""
        self.dest_lines += len(lines)
        self.dest_blocks += module_blocks
        return new, self.dest_blocks, module_blocks

    def run(self, module: str, block: str) -> int:
        return self.modules[module] + int(block, 16)