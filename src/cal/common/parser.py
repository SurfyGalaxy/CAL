def parse(file: pathlib.Path) -> list[list]:
    from pathlib import Path
    from importlib import resources
    import json
    
    from . import converter
    from . import helper

    if not Path(resources.files(__package__).joinpath("opcodes.json")).is_file():
        import sys
        print(f"MissingResourceError: Internal file 'opcodes.json' not found")
    with open(resources.files(__package__).joinpath("opcodes.json")) as f:
        opcodes = json.load(f)

    data = converter.load_css(file)
    functions = []
    for func_index, func in enumerate(data):
        if len(func) == 0:
            continue
        codes = []
        for code_index, code in enumerate(func):
            opcode = code[:2]
            flags = code[2:4]
            param_1 = code[4:6]
            param_2 = code[-2:]
            if opcode not in opcodes:
                import sys
                print(f"InvalidOpcodeError: Unknown opcode 0x{opcode}\nInstruction Position: B{len(functions) + 1}/L{len(codes) + 1}")
                sys.exit(1)
            done_code = [opcodes[opcode][0]]
            if opcodes[opcode][1] == 0:
                if int(flags, 16) > 0:
                    flag_1, flag_2 = flags
                    from ..lang.ram import ram

                    if '1' in flags:
                        if flag_1 == "1":
                            param_1 = (ram.read, param_1)
                        if flag_2 == "1":
                            param_2 = (ram.read, param_2)
                    if '2' in flags:
                        if flag_1 == '2':
                            param_1 = (ram.read, param_1, None)
                        if flag_2 == '2':
                            param_2 = (ram.read, param_2, None)
                done_code.extend([param_1, param_2])
            else: # Flags is a param
                done_code.extend([flags, param_1, param_2])
            codes.append(done_code)
        functions.append(codes)
    return functions