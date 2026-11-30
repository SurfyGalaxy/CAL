class Disk:
    def __init__(self):
        self.contents = {}
        self.max_address = 0xFFFF
        self.max_value = 0xFF
        self.template_top = ".data {\n"
        self.template_bottom = "   color: #000000;\n}"
    
    def reload_cache(self):
        from pathlib import Path
        from . import helper
        from . import converter
        positions = converter.load_css(Path(helper.resource_path("disk.css")))
        for data in positions[0]:
            address = data[:4]
            value = data[4:-2]
            self.contents[int(address, 16)] = int(value, 16)
    
    def write(self, address, value):
        if (0 <= address <= self.max_address) and (0 <= value <= self.max_value):
            if value > 0:
                self.contents[address] = value
            else:
                del self.contents[address]
        else:
            from . import error
            error.traceback(error.RAM_WRITE_ERR)

    def read(self, address):
        if (0 <= address <= self.max_address):
            return self.contents.get(address, 0x00)
        else:
            from . import error
            error.traceback(error.RAM_READ_ERR)
    
    def write_to_disk(self):
        from pathlib import Path
        from . import helper
        string_codes = self.template_top
        for address, value in self.contents.items():
            string_codes = string_codes + f"   color: #{address:04X}{value:02X}00;\n"
        complete = string_codes + self.template_bottom
        with open(Path(helper.resource_path("disk.css")), "w") as f:
            f.write(complete)
    
    def dump_cache(self):
        return self.contents

a = Disk()
a.reload_cache()
print(a.dump_cache())
print(a.read(0x0000))
a.write(0x0000, 0x00)
print(a.read(0x0000))
a.write(0xABCD, 0xAA)
a.write_to_disk()