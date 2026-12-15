import json
import re
import sys
from importlib import resources
from pathlib import Path
from io import StringIO

from dotenv import dotenv_values

from .linker import Linker

def verify_hex(string: str) -> bool:
    return bool(re.fullmatch(r"^(?:\[[0-9A-F]{2}\]|[0-9A-F]{2}|(?:\[\[[0-9A-F]{2}\]\]))$", string))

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
        if re.fullmatch(r"^(?:0[1-9A-E])$", code.upper()): # 2 params
                    if len(command) != 3:
                        print(f"SyntaxError: {command[0]} expects 2 parameters, got {len(command) - 1}\nLine {expression[0]}: '{line_string}'")
                        sys.exit(1)
                    flags = ""
                    params = ""
                    for index, param in enumerate(command[1:]):
                        param = param.upper().strip(',')
                        if not verify_hex(param):
                            print(f"SyntaxError: Invalid hex\nLine{expression[0]}: '{line_string}'")
                            sys.exit(1)
                        if '[' in param:
                            if len(param) == 4:
                                flags = flags + '1'
                                params = params + param[1:-1]
                                continue
                            else:
                                flags = flags + '2'
                                params = params + param[2:-2]
                                print(params)
                                continue
                        if index == 0:
                            if 'J' in command[0].upper() or command[0] == "CALL": # Because JMP offsets are a pain
                                param = f"{(int(param, 16) - 0):02X}"
                        flags = flags + '0'
                        params = params + param
                    complete = complete + f"color: #{code}{flags}{params};\n"

        elif code.upper() == "0F": # RET
            if len(command) != 1:
                        print(f"SyntaxError: {command[0]} expects 0 parameters, got {len(command) - 1}\nLine {expression[0]}: '{line_string}'")
                        sys.exit(1)
            complete = complete + f"color: #0F000000;\n"

        elif code == "00": # EXIT
            if len(command) != 2:
                        print(f"SyntaxError: {command[0]} expects 1 parameter, got {len(command) - 1}\nLine {expression[0]}: '{line_string}'")
                        sys.exit(1)
            param = command[1].upper()
            if not verify_hex(param):
                print(f"SyntaxError: Invalid hex\nLine{expression[0]}: '{line_string}'")
                sys.exit(1)
            if '[' in param:
                if len(param) == 4: # [XX]
                    complete = complete + f"color: #0010{param[1:-1]}00;\n"
                else: # [[XX]]
                    complete = complete + f"color: #0020{param[2:-2]}00;\n"
            else:
                complete = complete + f"color: #0000{param}00;\n"
        
        elif code in {"10", "11"}: # READ | WRITE
            if len(command) != 3:
                        print(f"SyntaxError: {command[0]} expects 2 parameters, got {len(command) - 1}\nLine {expression[0]}: '{line_string}'")
                        sys.exit(1)
            param1 = command[1].upper().strip(',')
            param2 = command[2].upper()

            if (not re.fullmatch(r"^(?:[0-9A-F]{2})$", param1)) or (not re.fullmatch(r"^(?:[0-9A-F]{4})$", param2)):
                print(f"SyntaxError: Invalid hex\nLine{expression[0]}: '{line_string}'")
                sys.exit(1)
            complete = complete + f"color: #{code}{param1}{param2};\n"
        
        elif code == "BLOCK": 
            if len(command) != 1:
                print(f"SyntaxError: {command[0]} expects 0 parameters, got {len(command) - 1}\nLine {expression[0]}: '{line_string}'")
                sys.exit(1)
            complete = complete + f"color: #FFFFFF;\n{'}'}\n.block{block} {'{'}\n"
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
            complete = f"{complete}RUN\n"
    
    complete = f".block{offset} {'{'}\n{complete}color: #FFFFFF;\n{'}'}"
    
    linker = Linker(block, line)
    for module in to_link:
        a = linker.link(Path(module))
        if not a:
            continue
        string, total_length, new_length = a
        complete = f"{complete}\n{assemble(string, None, total_length - new_length)}"
    
    replacements = []
    for call in to_run:
        replacements.append(f"color: #0E00{linker.run(call[0], call[1]):02X}00;")
    complete = complete.split('\n')
    for index, line in enumerate(complete):
        if line == "RUN":
            complete[index] = replacements.pop(0)
    complete = '\n'.join(complete)
    if output is None:
        return complete
    with open(output, 'w') as f:
        print("AA")
        f.write(complete)