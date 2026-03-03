import json
from pathlib import Path


class Config:
    def __init__(
        self, path: Path = Path("../resources/configs/python/mainConfig.json")
    ):
        with open(path, "r") as f:
            self.data = json.load(f)

    def get_csv_base(self) -> str:
        return self.data["paths"]["csv_base"]

    def get_json_base(self) -> str:
        return self.data["paths"]["json_base"]

    def get_xml_base(self) -> str:
        return self.data["paths"]["xml_base"]

    def get_step_subfolder(self, stepID: str) -> str:
        return self.data["paths"]["step_subfolders"][stepID]

    def get_file_subnames(self, stepID) -> dict[str, str]:
        return self.data["paths"]["step_file_subnames"][stepID]

    def get_csv_extension(self) -> str:
        return self.data["paths"]["file_extensions"]["csv"]

    def get_json_extension(self) -> str:
        return self.data["paths"]["file_extensions"]["json"]

    def get_xml_extension(self) -> str:
        return self.data["paths"]["file_extensions"]["xml"]
