import sys
SYNTAX_ERR = 0
DIVZERO = 1
MAX_DEPTH = 2
RAM_WRITE_ERR = 3
RAM_READ_ERR = 4
FILENOTFOUND = 5
INTERNALMISSING = 6

def traceback(error, position=("UNKNOWN", "UNKNOWN")):
    print(error, position)
    sys.exit(error * 10)