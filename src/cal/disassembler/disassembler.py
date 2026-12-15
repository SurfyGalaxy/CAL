from pathlib import Path

def disassemble(file, output):
    from ..common import parser
    program = parser.parse(file)

    blocks = []
    for index, block in enumerate(program):
        lines = []
        for line in block:
            if line[0] == "print_":
                line_string = "PRINT"
            else:
                line_string = line[0].upper()
            
            for index, param in enumerate(line[1:]):
                if isinstance(param, tuple):
                    param = f"[{param[1]}]"
                if index + 1 == len(line[1:]):
                    line_string = f"{line_string} {param}"
                else:
                    line_string = f"{line_string} {param},"    
            lines.append(line_string)
        blocks.append(lines)
    
    string = ""
    line_number = 1
    for index, block in enumerate(blocks):
        if index != 0:
            string = f"{string}\n{line_number}=BLOCK"
            line_number += 1
        for line in block:
            string = f"{string}\n{line_number}=\"{line}\""
            line_number += 1
    
    with open(output, 'w') as f:
        f.write(string.strip())