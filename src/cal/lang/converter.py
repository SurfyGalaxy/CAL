from pathlib import Path

def load_css(file: Path) -> dict:
    function = 0
    if not file.is_file():
        from . import error
        error.traceback(error.FILENOTFOUND)
    with open(file) as f:
        data = f.read()
    split_data = data.split("}\n")

    stripped_funcs = []
    for func in split_data:
        temp = func.split("{")
        if len(temp) >= 2:
            stripped_funcs.append(temp[1].strip())
    func_unterminated_colours = []

    for func in stripped_funcs:
        tokens = func.split()
        colours = []
        for index, token in enumerate(tokens):
            if token.lower() == "color:":
                colours.append(tokens[index + 1][1:-1])
        func_unterminated_colours.append(colours)
    
    complete_colours = []
    for func in func_unterminated_colours:
        if len(func) > 1:
            complete_colours.append(func[:-1])
        else:
            complete_colours.append([])

    return complete_colours