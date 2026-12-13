class Ram:
    def __init__(self):
        self.contents = {}
        self.max_address = 0xFF
        self.max_value = 0xFF
    
    def write(self, address, value):
        if value > 0:
            self.contents[address] = value
        elif address in self.contents:
            del self.contents[address]

    def read(self, address):
        return self.contents.get(address, 0x00)
    
    def dump(self):
        return self.contents

ram = Ram()