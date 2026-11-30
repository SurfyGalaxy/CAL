class Ram:
    def __init__():
        self.contents = {}
        self.max_address = 0xFF
        self.max_value = 0xFF
    
    def write(self, address, value):
        if (0 <= address <= self.max_address) and (0 <= value <= self.max_value):
            self.contents[address] = value
        else:
            import error
            error.traceback(error.RAM_WRITE_ERR)

    def read(self, address):
        if (0 <= address <= self.max_address):
            return self.contents.get(address, 0x00)
        else:
            import error
            error.traceback(error.RAM_READ_ERR)