import json
import re
import sys
from importlib import resources
from pathlib import Path

from dotenv import dotenv_values

def verify_hex(string: str, double_length: bool = False) -> bool:
    if not double_length:
        return bool(re.fullmatch(r"^(?:\[[0-9A-F]{2}\]|[0-9A-F]{2})$", string))
    else:
        return bool(re.fullmatch(r"^(?:\[[0-9A-F]{4}\]|[0-9A-F]{4})$", string))

def assemble(file: Path, output: Path) -> Path:
    lines = sorted(dotenv_values(file).items(), key=lambda item: int(item[0]))

    if not Path(resources.files(__package__).joinpath("opcodes.json")).is_file():
        from . import error
        error.traceback(error.INTERNALMISSING)
    with open(resources.files(__package__).joinpath("opcodes.json")) as f:
        opcodes = json.load(f)
    
    complete = ""
    block = 1
    for expression in lines:
        command = expression[1].split(" ")
        if len(expression) != 2: # idek if .env can be just a key
            print("Syntax error 1")
            sys.exit(1)
        if len(command) < 2 and command[0].upper() != "BLOCK":
            print("Syntax error 2")
            sys.exit(1)
        if command[0].upper() not in opcodes:
            print("Syntax error 3")
            sys.exit(1)

        code = opcodes[command[0].upper()]
        if re.fullmatch(r"^(?:0[1-9A-E])$", code.upper()): # 2 params
                    if len(command) != 3:
                        print("Syntax error 4")
                        sys.exit(1)
                    flags = ""
                    params = ""
                    for param in command[1:]:
                        param = param.upper().strip(',')
                        if not verify_hex(param):
                            print("Syntax error 5")
                            sys.exit(1)
                        if '[' in param:
                            flags = flags + '1'
                            params = params + param[1:-1]
                            continue
                        flags = flags + '0'
                        params = params + param
                    complete = complete + f"color: #{code}{flags}{params};\n"

        elif code.upper() == "0F": # RET
            if len(command) != 1:
                        print("Syntax error 6")
                        sys.exit(1)
            complete = complete + f"color: #0F000000;\n"

        elif code == "00": # EXIT
            if len(command) != 2:
                        print("Syntax error 7")
                        sys.exit(1)
            param = command[1].upper()
            if not verify_hex(param):
                print("Syntax error 8")
                sys.exit(1)
            if '[' in param:
                complete = complete + f"color: #0010{param}00;\n"
            else:
                complete = complete + f"color: #0000{param}00;\n"
        
        elif code in {"10", "11"}: # READ | WRITE
            if len(command) != 3:
                        print("Syntax error 9")
                        sys.exit(1)
            param1 = command[1].upper().strip(',')
            param2 = command[2].upper()

            if (not re.fullmatch(r"^(?:[0-9A-F]{2})$", param1)) or (not re.fullmatch(r"^(?:[0-9A-F]{4})$", param2)):
                print("Syntax error")
                sys.exit(1)
            if "00" in {param1, param2}:
                print("Syntax Error")
                sys.exit(1)
            complete = complete + f"color: #{code}{int(param1, 16) - 1}{int(param2, 16) - 1};\n"
        
        elif code == "ZZ": # BLOCK
            if len(command) != 1:
                print("Syntax error 10")
                sys.exit(1)
            complete = complete + f"color: #FFFFFF;\n{'}'}\n.block{block} {'{'}\n"
    
    complete = f".block0 {'{'}\n{complete}color: #FFFFFF;\n{'}'}"

    with open(output, 'w') as f:
        f.write(complete)