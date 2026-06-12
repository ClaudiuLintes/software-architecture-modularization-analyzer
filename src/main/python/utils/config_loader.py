import json
from pathlib import Path
from utils.paths import MAIN_CONFIG_PATH


class Config:
    def __init__(self, path: Path = Path(MAIN_CONFIG_PATH)):
        with open(path, "r") as f:
            self.data = json.load(f)

    """ Config functions for csv files """

    def get_supported_input_file_types(self) -> list[str]:
        return self.data["supported_input_file_types"]

    def get_csv_base(self) -> str:
        return self.data["paths"]["csv_base"]

    def get_step_subfolder(self, stepID: str) -> str:
        return self.data["paths"]["step_subfolders"][stepID]

    def get_file_subnames(self, stepID) -> dict[str, str]:
        return self.data["paths"]["step_dataframes_to_file_subnames"][stepID]

    def get_csv_extension(self) -> str:
        return self.data["paths"]["file_extensions"]["csv"]

    """ Config functions for sqlite database"""

    def get_step_dataframe_list(self, stepID) -> list[str]:
        return self.data["paths"]["step_dataframes_to_file_subnames"][stepID].keys()

    def get_table_name_from_table_alias(self, key: str) -> str:
        return self.data["sqlite"]["tables"][key]

    def get_table_dict_from_dataframe(self, stepID, dataframeID) -> dict[str, str]:
        result = self.data["sqlite"]["steps_dataframes_to_tables_aliases"][stepID][
            dataframeID
        ]
        result["table_name"] = self.get_table_name_from_table_alias(
            result["table_alias"]
        )
        return result
