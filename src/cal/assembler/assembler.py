import json
import re
import sys
from importlib import resources
from pathlib import Path
from io import StringIO

from dotenv import dotenv_values

from . import linker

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
                complete = f"{complete}66{code}{flags}{param_data}"
            else:
                complete = f"{complete}{code}{flags}{param_data}"
        
        elif code == "BLOCK": 
            if len(command) != 1:
                print(f"SyntaxError: {command[0]} expects 0 parameters, got {len(command) - 1}\nLine {expression[0]}: '{line_string}'")
                sys.exit(1)
            complete = f"{complete}FF"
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
                    print(f"SyntaxError: Invalid hex\nLine{expression[0]}: '{line_string}'")
                    sys.exit(1)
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


    module_strings = []
    modules = {}
    for module in to_link:
        if Path(module).stem in modules:
            print(f"DualIncludeError: Module '{module}' included twice")
        string = assemble(Path(module), None)
        module_strings.append(string)
        module_length = len(string.split("FF"))
        modules[Path(module).stem] = module_length
    fragments = complete.split("RR")
    program_length = len(fragments)
    program_tape = fragments[0]
    for index, call in enumerate(to_run, start=1):
        program_tape += f"{modules[call[0]] + int(call[1], 16):08X}{fragments[index]}"
    complete = program_tape
    for module in module_strings:
        complete += f"FF{module}"
    if len(complete) % 8 > 0:
        error = 4 - (len(complete) % 8 // 2)
        complete += "90" * error
    program_string = complete
    complete_blocks = [complete[i : i + 8] for i in range(0, len(complete), 8)]
    complete = f".block{offset} {'{'}"
    func = 1 + offset
    for block in complete_blocks:
        byte = [block[i : i + 2] for i in range(0, len(block), 2)]
        color = ''
        end = False
        for index, part in enumerate(byte):
            if part == "FF":
                color = color + "90" * (4 - index)
                end = True
            else:
                color = f"{color}{part}"
        if end:
            if color == "90909090":
                complete += f"\ncolor: #FFFFFFFF;{'}'}\n.block{func} {'{'}"
            else:
                complete += f"\ncolor: #{color};\ncolor: #FFFFFF;\n{'}'}\n.block{func} {'{'}"
            func += 1
        else:
            complete += f"\ncolor: #{color};"
    complete += "\ncolor: #FFFFFF;\n}"
    
    if output is None:
        return program_string
    with open(output, 'w') as f:
        f.write(complete)