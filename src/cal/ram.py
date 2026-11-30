class Ram:
    def __init__(self):
        self.contents = {}
        self.max_address = 0xFF
        self.max_value = 0xFF
    
    def write(self, address, value):
        if (0 <= address <= self.max_address) and (0 <= value <= self.max_value):
            if value > 0:
                self.contents[address] = value
            else:
                del self.contents[address]
        else:
            import error
            error.traceback(error.RAM_WRITE_ERR)

    def read(self, address):
        if (0 <= address <= self.max_address):
            return self.contents.get(address, 0x00)
        else:
            import error
            error.traceback(error.RAM_READ_ERR)
    
    def dump(self):
        return self.contents

a = Ram()
a.write(0x00, 0xFF)
a.write(0xF1, 0xAB)
print(a.read(0xF1))
print(a.read(0xFF))
a.write(0xF1, 0x00)
print(a.dump())