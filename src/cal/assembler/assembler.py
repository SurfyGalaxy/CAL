import json
import re
import sys
from importlib import resources
from pathlib import Path
from io import StringIO

from dotenv import dotenv_values

JUMPS = {"JMP", "JE", "JZ", "JNE", "JNZ", "JB", "JA", "JAE", "JBE"}  # every jump mnemonic in opcodes.json

def verify_hex(string: str) -> bool:
    brackets = 0
    for char in string:
        if char == '[':
            brackets += 1
        elif char == ']':
            brackets -= 1
        elif not bool(re.fullmatch(r"[0-9A-F]", char)):
            return False
    if brackets == 0:
        return True
    return False

def split_blocks(hex_string: str) -> list[str]:
    return hex_string.split("ZZ")

def assemble(file: Path | str, output: Path | None, offset: int = 0):
    if isinstance(file, str):
        lines = sorted(dotenv_values(stream=StringIO(file)).items(), key=lambda item: int(item[0]))
    else:
        lines = sorted(dotenv_values(file).items(), key=lambda item: int(item[0]))

    if not Path(resources.files(__package__).joinpath("opcodes.json")).is_file():
        from . import error
        error.traceback(error.INTERNALMISSING)
    with open(resources.files(__package__).joinpath("opcodes.json")) as f:
        opcodes = json.load(f)
    
    complete = ""
    to_link = []
    to_link_names = []
    to_run = []
    block = 1 + offset
    line = 0
    for expression in lines:
        line += 1
        line_string = f"{expression[0]}={expression[1]}"
        command = expression[1].split(" ")
        if expression[1] == '': # because envs can do this for some reason
            print(f"SyntaxError: Key is missing a value\nLine {expression[0]}: '{line_string}'")
            sys.exit(1)
        if command[0].upper() not in opcodes:
            print(f"SyntaxError: Unknown keyword '{command[0]}'\nLine {expression[0]}: '{line_string}'")
            sys.exit(1)

        code = opcodes[command[0].upper()]

        if code.upper() == "0F": # RET
            if len(command) != 1:
                        print(f"SyntaxError: {command[0]} expects 0 parameters, got {len(command) - 1}\nLine {expression[0]}: '{line_string}'")
                        sys.exit(1)
            complete = f"{complete}0F"

        elif code in ("00", "15"): # EXIT, NOT
            if len(command) != 2:
                        print(f"SyntaxError: {command[0]} expects 1 parameter, got {len(command) - 1}\nLine {expression[0]}: '{line_string}'")
                        sys.exit(1)
            param = command[1].upper()
            param_data = param.strip("[]")
            if not verify_hex(param):
                print(f"SyntaxError: Invalid hex\nLine{expression[0]}: '{line_string}'")
                sys.exit(1)
            flags = f"{(len(param) - len(param_data)) // 2}0"
            if len(param_data) > 2:
                complete = f"{complete}66{code}{flags}{int(param_data, 16):08X}"
            else:
                complete = f"{complete}{code}{flags}{int(param_data, 16):02X}"
        
        elif code == "BLOCK": 
            if len(command) != 1:
                print(f"SyntaxError: {command[0]} expects 0 parameters, got {len(command) - 1}\nLine {expression[0]}: '{line_string}'")
                sys.exit(1)
            complete = f"{complete}ZZ"
            block += 1
        
        elif code == "INCLUDE": 
            if len(command) != 2:
                print(f"SyntaxError: {command[0]} expects 1 parameter, got {len(command) - 1}\nLine {expression[0]}: '{line_string}'")
                sys.exit(1)
            if not Path(command[1]).is_file():
                print(f"FileNotFoundError: INCLUDE '{command[1]}' not found\nLine {expression[0]}: '{line_string}'")
                sys.exit(1)
            to_link.append(command[1])
            to_link_names.append(Path(command[1]).stem)
        
        elif code == "RUN":
            if len(command) != 3:
                print(f"SyntaxError: {command[0]} expects 2 parameters, got {len(command) - 1}\nLine {expression[0]}: '{line_string}'")
                sys.exit(1)
            module = command[1].strip(',')
            if module not in to_link_names:
                print(f"ModuleNotFound: Module '{module}' not found\nLine {expression[0]}: '{line_string}'")
            to_run.append((module, command[2]))
            complete = f"{complete}660E00RR00000000"

        
        elif re.fullmatch(r"^[0-9A-F]{2}$", code.upper()): # 2 params
            if len(command) != 3:
                print(f"SyntaxError: {command[0]} expects 2 parameters, got {len(command) - 1}\nLine {expression[0]}: '{line_string}'")
                sys.exit(1)
            flags = ""
            params = []
            extended = False
            for index, param in enumerate(command[1:]):
                param = param.upper().strip(',')
                param_data = param.strip("[]")
                if not verify_hex(param):
                    print(f"SyntaxError: Invalid hex\nLine {expression[0]}: '{line_string}'")
                    sys.exit(1)
                if index == 0 and command[0].upper() in JUMPS and param == param_data:
                    param_data = f"{int(param_data, 16) + offset:X}"   # relocate block target
                    param = param_data
                flags = f"{flags}{(len(param) - len(param_data)) // 2}"
                if len(param_data) > 2:
                    extended = True
                params.append(param_data)
            for index, param in enumerate(params):
                if extended:
                    params[index] = f"{int(param, 16):08X}"
                    continue
                params[index] = f"{int(param, 16):02X}"
            params = ''.join(params)
            if extended:
                complete = f"{complete}66{code}{flags}{params}"
            else:
                complete = f"{complete}{code}{flags}{params}"

    print(complete)
    # --- link modules ---
    module_strings = []
    module_starts = {}
    next_start = block          # offset + number of blocks in the main program
    for path in to_link:
        stem = Path(path).stem
        if stem in module_starts:
            print(f"DualIncludeError: Module '{path}' included twice")
            sys.exit(1)
        string = assemble(Path(path), None, next_start)
        module_strings.append(string)
        module_starts[stem] = next_start
        next_start += len(split_blocks(string))

    # --- resolve RUN placeholders ---
    fragments = complete.split("RR")
    program_tape = fragments[0]
    for index, (module, target) in enumerate(to_run, start=1):
        address = module_starts[module] + int(target, 16)
        program_tape += f"{address:08X}{fragments[index]}"

    program_string = program_tape + "".join(f"ZZ{m}" for m in module_strings)

    if output is None:
        return program_string

    # --- emit blocks: every ZZ starts a new block ---
    out = []
    for n, blk in enumerate(split_blocks(program_string), start=offset):
        blk += "90" * (-(len(blk) // 2) % 4)      # pad to a multiple of 4 bytes
        out.append(f".block{n} {{")
        for i in range(0, len(blk), 8):
            out.append(f"color: #{blk[i:i+8]};")
        out.append("color: #FFFFFF;")
        out.append("}")

    with open(output, "w") as f:
        f.write("\n".join(out) + "\n")