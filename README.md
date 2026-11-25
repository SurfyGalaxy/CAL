RR              GG                   BB      AA
00 = exit       register or real?    code    unused
01 = move       "                    target  value
02 = add        "                    target  value
03 = subtract   "                    target  value
04 = multiply   "                    target  value
05 = divide     "                    target  value
06 = print      "                    value
07 = JMP        "                    func #
08 = JNZ/JNE    "                    func #
09 = JZ/JE      "                    func #
0A = JG         "                    func #
0B = JL         "                    func #
0C = JGE        "                    func #
0D = JLE        "                    func #
0E = CALL       "                    func #
0F = RET        "                    func #
10 = CMP