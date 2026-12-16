class computer():
    def __init__(self, program: str):
        from pathlib import Path

        from ..common import parser
        from .disk import disk
        self.ZF = False
        self.CF = False 
        self.line = 0 # Line # within 1 block
        self.block = 0 # Which block to look in
        self.stack = []
        self.tick = 0

        self.PROGRAM = parser.parse(Path(program))
        disk.reload_cache()
    
    def lookup(self, param):
        from .ram import ram
        if isinstance(param, tuple):
            return f"{ram.read(int(self.lookup(param[1]), 16)):02X}"
        return param
    def step(self):
        try:
            instruction = self.PROGRAM[self.block][self.line]
        except IndexError:
            import sys
            print(f"InvalidJumpError: Jumped to a non-existent position B{self.block}/L{self.line + 1}")
            sys.exit(1)
        params = []
        opcode = instruction[0]
        for param in instruction[1:]:
            params.append(self.lookup(param))
        
        method = getattr(self, opcode)
        self.past_position = f"B{self.block}/L{self.line + 1}"

        print(f"Tick {self.tick}: \nPosition: B{self.block}/L{self.line}\nInstruction: {opcode} {params}\n")
        import time
        time.sleep(0.1)
        self.tick += 1
        method(params)

        try:
            if self.line + 1 < len(self.PROGRAM[self.block]):
                self.line += 1
            else:
                import sys
                self.shutdown()
                sys.exit()
        except IndexError:
            import sys
            print(f"InvalidJumpError: Jumped to a non-existent position B{self.block}/L{self.line + 1}\nInstruction position: {self.past_position}")
            sys.exit(1)
    
    def shutdown(self):
        from .disk import disk
        disk.write_to_disk()

    def exit(self, a): # exit(<0>)
        import sys
        self.shutdown()
        sys.exit(int(a[0], 16))

    def MOV(self, a): # {<0>} = <1>
        from .ram import ram
        ram.write(int(a[0], 16), int(a[1], 16))
    
    def ADD(self, a): # {<0>} += <1>
        from .ram import ram
        result = ram.read(int(a[0], 16)) + int(a[1], 16)
        if result > 0xFFFFFFFF:
            self.CF = True
        else:
            self.CF = False
        
        result = result & 0xFFFFFFFF
        if result == 0x00000000:
            self.ZF = True
        else:
            self.ZF = False
        ram.write(int(a[0], 16), result)
    
    def SUB(self, a): # {<0>} -= <1>
        from .ram import ram
        result = ram.read(int(a[0], 16)) - int(a[1], 16)
       
        self.CF = ram.read(int(a[0], 16)) < int(a[1], 16)
        
        result = result & 0xFFFFFFFF
        if result == 0x00000000:
            self.ZF = True
        else:
            self.ZF = False
        ram.write(int(a[0], 16), result)
    
    def MUL(self, a): # {<0>} *= <1>
        from .ram import ram
        result = ram.read(int(a[0], 16)) * int(a[1], 16)
        if result > 0xFFFFFFFF:
            self.CF = True
        else:
            self.CF = False
        
        result = result & 0xFFFFFFFF
        if result == 0x00000000:
            self.ZF = True
        else:
            self.ZF = False
        ram.write(int(a[0], 16), result)
    
    def DIV(self, a): # {<0>} /= <1>
        if int(a[1], 16) == 0:
            import sys
            print(f"DivideByZeroError: Attempted division by zero\nInstruction position: B{self.block}/L{self.line + 1}")
            sys.exit(1)

        from .ram import ram
        result = ram.read(int(a[0], 16)) // int(a[1], 16)
        if result > 0xFFFFFFFF:
            self.CF = True
        else:
            self.CF = False
        
        result = result & 0xFFFFFFFF
        if result == 0x00000000:
            self.ZF = True
        else:
            self.ZF = False
        ram.write(int(a[0], 16), result)
    
    def print_(self, a): # From <0>, print <1> bytes of ascii
        from .ram import ram
        amount = int(a[1], 16)
        offset = 0
        string = ""
        while amount > 0:
            string += bytes.fromhex(f"{ram.read(int(a[0], 16) + offset):02X}").decode("ascii")
            amount -= 1
            offset += 1
        print(string, end="")

    def printf(self, a): # From <0>, print <1> bytes of hex codes 
        from .ram import ram
        amount = int(a[1], 16)
        offset = 0
        string = ""
        while amount > 0:
            string += f"{ram.read(int(a[0], 16) + offset):02X} "
            amount -= 1
            offset += 1
        print(string)

    def JMP(self, a): # Jump to block <0>, line <1>
        self.block = int(a[0], 16)
        self.line = int(a[1], 16) - 1
    
    def JNZ(self, a): # Jump to block <0>, line <1> if ZF = False
        if not self.ZF:
            self.JMP(a)
    
    def JZ(self, a): # Jump to block <0>, line <1> if ZF = True
        if self.ZF:
            self.JMP(a)
    
    def JA(self, a): # Jump to block <0>, line <1> if ZF = False and CF = False
        if not self.ZF and not self.CF:
            self.JMP(a)
    
    def JB(self, a): # Jump to block <0>, line <1> if CF = True
        if self.CF:
            self.JMP(a)
    
    def CMP(self, a): # <0> - <1>, discard result, update flags
        from .ram import ram
        result = ram.read(int(a[0], 16)) - int(a[1], 16)

        self.CF = ram.read(int(a[0], 16)) < int(a[1], 16)
        
        result = result & 0xFFFFFFFF
        if result == 0x00000000:
            self.ZF = True
        else:
            self.ZF = False
    
    def CALL(self, a): # Like JMP but stores a reference to the stack to RET to later
        self.stack.append([str(self.block), str(self.line)])
        self.JMP(a)
    
    def RET(self, a): # Return to last CALL location, or to the start if there is no CALLs in the stack
        if len(self.stack) > 0:
            block, line = self.stack.pop(-1)
            self.JMP([block, str(int(line) + 1)])
        else:
            import sys
            sys.exit()
    
    def write(self, a): # !TYPE 1 OPERATION! Write <0> to memory address <1><2>
        from .disk import disk
        from .ram import ram
        disk.write(int(a[1], 16), int(a[0], 16))
    
    def read(self, a): # !TYPE 1 OPERATION! Basically MOV <0>, <1><2>
        from .disk import disk
        from .ram import ram
        ram.write(int(a[0], 16), disk.read(int(a[1], 16)))

    def AND(self, a):
        from .ram import ram
        result = ram.read(int(a[0], 16)) & int(a[1], 16)

        self.CF = False
        
        result = result & 0xFFFFFFFF
        if result == 0x00000000:
            self.ZF = True
        else:
            self.ZF = False
        ram.write(int(a[0], 16), result)

    def OR(self, a):
        from .ram import ram
        result = ram.read(int(a[0], 16)) | int(a[1], 16)

        self.CF = False
        
        result = result & 0xFFFFFFFF
        if result == 0x00000000:
            self.ZF = True
        else:
            self.ZF = False
        ram.write(int(a[0], 16), result)
    
    def XOR(self, a):
        from .ram import ram
        result = ram.read(int(a[0], 16)) ^ int(a[1], 16)

        self.CF = False
        
        result = result & 0xFFFFFFFF
        if result == 0x00000000:
            self.ZF = True
        else:
            self.ZF = False
        ram.write(int(a[0], 16), result)
    
    def NOT(self, a):
        from .ram import ram
        result = ~ram.read(int(a[0], 16))
        result = result & 0xFFFFFFFF
        ram.write(int(a[0], 16), result)
    
    def SLL(self, a):
        from .ram import ram
        result = ram.read(int(a[0], 16)) << int(a[1], 16)

        self.CF = bool(ram.read(int(a[0], 16)) >> (32 - int(a[1], 16)) & 1)
        
        result = result & 0xFFFFFFFF
        if result == 0x00000000:
            self.ZF = True
        else:
            self.ZF = False
        ram.write(int(a[0], 16), result)

    def SLR(self, a):
        from .ram import ram
        result = (ram.read(int(a[0], 16)) & 0xFFFFFFFF) >> int(a[1], 16)

        self.CF = bool((ram.read(int(a[0], 16)) >> (int(a[1], 16) - 1)) & 1)
        
        result = result & 0xFFFFFFFF
        if result == 0x00000000:
            self.ZF = True
        else:
            self.ZF = False
        ram.write(int(a[0], 16), result)