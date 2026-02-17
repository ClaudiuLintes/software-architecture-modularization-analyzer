import json
from pathlib import Path

class Config:
    def __init__(self, path: Path = Path("../resources/configs/python/mainConfig.json")):
        with open(path, "r") as f:
            self.data = json.load(f)

    def csv_base(self) -> str:
        return self.data["paths"]["csv_base"]
    
    def json_base(self) -> str:
        return self.data["paths"]["json_base"]
    
    def xml_base(self) -> str:
        return self.data["paths"]["xml_base"]

    def step_subfolder(self, step_name: str) -> str:
        return self.data["paths"]["step_subfolders"][step_name]
    
    def step0_file_subname(self, file_key: str) -> str:
        return self.data["paths"]["step0_fileSubnames"][file_key]
    
    def csv_extension(self) -> str:
        return self.data["paths"]["file_extensions"]["csv"]
    
    def json_extension(self) -> str:
        return self.data["paths"]["file_extensions"]["json"]
    
    def xml_extension(self) -> str:
        return self.data["paths"]["file_extensions"]["xml"]
