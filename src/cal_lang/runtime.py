class computer():
    def __init__(self, program: str):
        from pathlib import Path

        from . import parser
        from .disk import disk
        self.ZF = False
        self.CF = False 
        self.line = 0 # Line # within 1 block
        self.block = 0 # Which block to look in
        self.stack = []

        self.MAX_STACK = 1000
        self.PROGRAM = parser.parse(Path(program))
        disk.reload_cache()
    
    def lookup(self, param):
        if isinstance(param, tuple):
            result = f"{param[0](int(param[1], 16)):02X}"
            return result
        return param
    
    def step(self):
        instruction = self.PROGRAM[self.block][self.line]
        if len(instruction) == 3:
            opcode, param_1, param_2 = instruction
            param_3 = None
        else:
            opcode, param_1, param_2, param_3 = instruction
        
        param_1 = self.lookup(param_1)
        param_2 = self.lookup(param_2)
        if param_3 is not None:
            param_3 = self.lookup(param_3)
        
        params = [param_1, param_2, param_3]
        method = getattr(self, opcode)
        method(params)

        if self.line + 1 < len(self.PROGRAM[self.block]):
            self.line += 1
        else:
            import sys
            shutdown()
            sys.exit()
    
    def shutdown(self):
        from .disk import disk
        disk.write_to_disk()
        print("Disk writing complete")

    def exit(self, a): # exit(<0>)
        import sys
        shutdown()
        sys.exit(int(a[0], 16))

    def MOV(self, a): # {<0>} = <1>
        from .ram import ram
        ram.write(int(a[0], 16), int(a[1], 16))
        print(f"RAM: {ram.dump()} ZF: {self.ZF} CF: {self.CF}")
    
    def ADD(self, a): # {<0>} += <1>
        from .ram import ram
        result = ram.read(int(a[0], 16)) + int(a[1], 16)
        if result > 0xFF:
            self.CF = True
        else:
            self.CF = False
        
        result = result & 0xFF
        if result == 0x00:
            self.ZF = True
        else:
            self.ZF = False
        ram.write(int(a[0], 16), result)
        print(f"RAM: {ram.dump()} ZF: {self.ZF} CF: {self.CF}")
    
    def SUB(self, a): # {<0>} -= <1>
        from .ram import ram
        result = ram.read(int(a[0], 16)) - int(a[1], 16)
        if result < 0:
            self.CF = True
        else:
            self.CF = False
        
        result = result & 0xFF
        if result == 0x00:
            self.ZF = True
        else:
            self.ZF = False
        ram.write(int(a[0], 16), result)
        print(f"RAM: {ram.dump()} ZF: {self.ZF} CF: {self.CF}")
    
    def MUL(self, a): # {<0>} *= <1>
        from .ram import ram
        result = ram.read(int(a[0], 16)) * int(a[1], 16)
        if result > 0xFF:
            self.CF = True
        else:
            self.CF = False
        
        result = result & 0xFF
        if result == 0x00:
            self.ZF = True
        else:
            self.ZF = False
        ram.write(int(a[0], 16), result)
        print(f"RAM: {ram.dump()} ZF: {self.ZF} CF: {self.CF}")
    
    def DIV(self, a): # {<0>} /= <1>
        if int(a[1], 16) == 0:
            from . import error
            error.traceback(error.DIVZERO, (self.block, self.line))

        from .ram import ram
        result = ram.read(int(a[0], 16)) // int(a[1], 16)
        if result > 0xFF:
            self.CF = True
        else:
            self.CF = False
        
        result = result & 0xFF
        if result == 0x00:
            self.ZF = True
        else:
            self.ZF = False
        ram.write(int(a[0], 16), result)
        print(f"RAM: {ram.dump()} ZF: {self.ZF} CF: {self.CF}")
    
    def print_(self, a): # From <0>, print <1> bytes of ascii
        from .ram import ram
        amount = int(a[1], 16)
        offset = 0
        string = ""
        while amount > 0:
            string += bytes.fromhex(str(ram.read(int(a[0], 16) + offset))).decode("ascii")
            amount -= 1
            offset += 1
        print(string)

    def printf(self, a): # From <0>, print <1> bytes of hex codes 
        from .ram import ram
        amount = int(a[1], 16)
        offset = 0
        string = ""
        while amount > 0:
            string += f"{ram.read(int(a[0], 16) + offset):02X}"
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
        if result < 0:
            self.CF = True
        else:
            self.CF = False
        
        result = result & 0xFF
        if result == 0x00:
            self.ZF = True
        else:
            self.ZF = False
        print(f"RAM: {ram.dump()} ZF: {self.ZF} CF: {self.CF}")
    
    def CALL(self, a): # Like JMP but stores a reference to the stack to RET to later
        self.block = int(a[0], 16)
        self.line = int(a[1], 16) - 1
        self.stack.append((self.block, self.line))
    
    def RET(self, a): # Return to last CALL location, or to the start if there is no CALLs in the stack
        if len(self.stack) > 0:
            self.block, self.linex = self.stack[-1]
            del self.stack[-1]
        else:
            self.JMP([0, 0])
    
    def write(self, a): # !TYPE 1 OPERATION! Write <0> to memory address <1><2>
        from .disk import disk
        disk.write(int(a[0], 16), int(a[1] + a[2], 16))