class Disk:
    def __init__(self):
        import converter
        from pathlib import Path
        import helper
        self.contents = {}
        self.max_address = 0xFFFF
        self.max_value = 0xFF
        self.template_top = ".data {\n"
        self.template_bottom = "color: #000000;\n}"
        positions = converter.load_css(Path(helper.resource_path("disk.css")))
        print(positions)
        for data in positions[0]:
            print(data[:4])
            print(data[4:-2])
    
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

disk = Disk()