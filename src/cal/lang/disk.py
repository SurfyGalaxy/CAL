class Disk:
    def __init__(self):
        self.contents = {}
        self.template_top = ".data {\n"
        self.template_bottom = "   color: #000000;\n}"
    
    def reload_cache(self):
        from pathlib import Path
        from ..common import helper
        from ..common import converter
        if not Path("disk.css").is_file():
            Path("disk.css").write_text(".data {\n}", encoding="utf-8")
        positions = converter.load_css(Path("disk.css"))
        positions = [positions[i : i + 16] for i in range(0, len(positions), 16)]
        for data in positions:
            address = data[:-8]
            value = data[8:]
            self.contents[int(address, 16)] = int(value, 16)
    
    def write(self, address, value):
        if value > 0:
            self.contents[address] = value
        elif address in self.contents:
            del self.contents[f"{address:08X}"]

    def read(self, address):
        return self.contents.get(address, 0x00)
    
    def write_to_disk(self):
        from pathlib import Path
        from ..common import helper
        string_codes = self.template_top
        for address, value in self.contents.items():
            string_codes = string_codes + f"   color: #{address:08X};\n    color: #{value:08X};\n"
        complete = string_codes + self.template_bottom
        with open(Path("disk.css"), "w") as f:
            f.write(complete)
    
    def dump_cache(self):
        return self.contents

disk = Disk()