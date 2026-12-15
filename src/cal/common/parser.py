def parse(file: pathlib.Path) -> list[list]:
    from pathlib import Path
    from importlib import resources
    import json
    from sys import exit
    
    from . import converter
    from . import helper
    from ..lang.ram import ram

    if not Path(resources.files(__package__).joinpath("opcodes.json")).is_file():
        import sys
        print(f"MissingResourceError: Internal file 'opcodes.json' not found")
    with open(resources.files(__package__).joinpath("opcodes.json")) as f:
        OPCODES = json.load(f)

    data = converter.load_css(file)
    data = [data[i : i + 2] for i in range(0, len(data), 2)]

    mode = "opcode"
    bytes_read = 0
    params_read = 0
    bytes_size = 1

    blocks = []
    lines = []
    flags = []
    params = []
    current_param = ''
    for index, byte in enumerate(data):
        if mode == "opcode":
            if byte in OPCODES:
                line = [OPCODES[byte]["function"]]
                length = OPCODES[byte]["length"]
                if length > 0:
                    mode = "flags"
                else:
                    bytes_size = 1
                    lines.append(line)
            elif byte == "FF":
                blocks.append(lines)
                lines = []
            elif byte == "66":
                if bytes_size == 4:
                    print("InvalidOpcodeError: 0x66 used when already using 32 bit parameters")
                    exit(1)
                bytes_size = 4
            elif byte != "90":
                print(f"InvalidOpcodeError: Unknown opcode 0x{byte}\nByte {index}")
                exit(1)
        elif mode == "flags":
            nibble1, nibble2 = byte
            if len(flags) + 2 > length: # Only needed 1
                flags.append(nibble1)
            else:
                flags.extend([nibble1, nibble2])
            if len(flags) == length:
                mode = "params"
        elif mode == "params":
            current_param = f"{current_param}{byte}"
            if len(current_param) == bytes_size * 2:
                redirection = int(flags.pop(0), 16)
                while redirection > 0:
                    current_param = (ram.read, current_param)
                    redirection -= 1
                params.append(current_param)
                current_param = ''
            if len(params) == length:
                line.extend(params)
                params = []
                lines.append(line)
                bytes_size = 1
                mode = "opcode"
    blocks.append(lines)
    return blocks