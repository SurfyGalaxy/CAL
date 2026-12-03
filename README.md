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

# CAL

CAL <small>CSS (Cascading Spread Sheets) Assembly-Like Language, pronounced similar to "cow" but not like cow</small> is a machine code language to run a small VM using a CSS file.

## VM Specs

- 256B RAM
- ~64KiB (65,535B) Disk
- 1 thread

## Language syntax

Most commands inside CAL are of the format `<opcode> <direct or reference> <param1> <param2>` (2B per section), with disk operations using `<opcode> <param1> <param2>` (2B, 2B, 4B).

The `direct or reference` param states wether the param in the same position is a direct access or a reference to RAM, with 0 meaning direct and 1 meaning RAM.

E.g. ("direct" means a literal, "reference" means it looks up the value from RAM):

| Bytes | param1 | param2 |
| ----- | ------ | ------ |
| 00 | direct | direct |
| 01 | direct | reference |
| 10 | reference | direct |
| 11 | reference | reference |

Inside documentation, XX found inside a hex statement is unused area which can be filled with any hex value, while __, -- and == are for parameters. ZZ is used for the direct or reference statement.

All assembly references are in x86 for Linux, with intel syntax

## Opcodes

### 00 - EXIT
`00ZZ__XX`

Exit with opcode `__`

```nasm
MOV RAX, 60
MOV RDI, __
syscall
```

### 01 - MOV
`01ZZ__--`

Set RAM `__` to `--`

```nasm
MOV __, --
```

### 02 - ADD
`02ZZ__--`

Add `--` to `__` and put the result in `__`

```nasm
ADD __, --
```

### 03 - SUB
`03ZZ__--`

Subtract `--` from `__` and put the result in `__`

```nasm
SUB __, --
```

### 04 - MUL
`04ZZ__--`

Multiply `__` by `--` and put the result in `__`

```nasm
MUL __, --
```

### 05 - DIV
`05ZZ__--`

Divide `__` by `--` using python floor division (towards negative infinity) and put the result in `__`

```nasm
DIV __, --
```

### 06 - PRINT
`06ZZ__--`

From the memory reference `__`, write `--` bytes as ASCII characters to the terminal

### 07 - PRINTF
`07ZZ__--`

From the memory reference `__`, write `--` bytes as raw hex to the terminal

### 08 - JMP
`08ZZ__--`

Jumpt to block `__`, line `--`

Also includes:

#### 09 - JNZ
#### 0A - JZ
#### 0B - JA
#### 0C - JB

Which work like their normal assembly counterparts (except for the 2D jumping)

### 0D - CMP

Works like its ASM counterpart

### 0E - CALL | 0F - RET

Works similar to `JMP`, however stores a reference to its position to return to by calling `RET`

### 10 - WRITE | 11 - READ
`10__--==` | `11__--==`

Write `__` to `--==`, where `--` is the 2 highest signifigance bits and `==` are the lower 2.

Read `--==` to `__` 

`__` is always a position in RAM
