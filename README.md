RR              GG                   BB      AA
00 = exit       register or real?    code    unused
01 = move       "                    value   target
02 = add        "                    value   target  
03 = subtract   "                    value   target
04 = multiply   "                    value   target
05 = divide     "                    value   target
06 = print      "                    value   target
07 = JMP        "                    func #
08 = JNZ/JNE    "                    func #
09 = JZ/JE      "                    func #
0A = JG         "                    func #
0B = JL         "                    func #
0C = JGE        "                    func #
0D = JLE        "                    func #
0E = CALL       "                    func #
0F = RET        "                    func #
10 = CMP        "                    func #
11 = Write disk Register #           Memory address (0000-FFFF) <- works like 1100FFFF is "Write contents of register 00 to FFFF in memory 
12 = Read       "                    Memory address (0000-FFFF)

Errors: 
0 SYNTAX_ERR - Invalid code used
1 DIVZERO - as named
2 MAX_DEPTH - reached index 1000
3 RAM_WRITE_ERR - out of range
4 RAM_READ_ERR - out of range
