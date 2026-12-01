def parse(file: pathlib.Path) -> list[list]:
    from pathlib import Path
    from importlib import resources
    import json
    
    from . import converter
    from . import helper

    if not Path(resources.files(__package__).joinpath("opcodes.json")).is_file():
        from . import error
        error.traceback(error.INTERNALMISSING)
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
            print((opcode, flags, param_1, param_2))
            if opcode not in opcodes:
                from . import error
                error.traceback(error.SYNTAX_ERR, (func_index, code_index))
            done_code = [opcodes[opcode][0]]
            if opcodes[opcode][1] == 0:
                if "1" in flags:
                    flag_1, flag_2 = flags
                    from .ram import ram
                    if flag_1 == "1":
                        param_1 = (ram.read, param_1)
                    if flag_2 == "1":
                        param_2 = (ram.read, param_2)
                done_code.extend([param_1, param_2])
            else: # Flags is a param
                done_code.extend([flags, param_1, param_2])
            codes.append(done_code)
        functions.append(codes)
    print(functions)