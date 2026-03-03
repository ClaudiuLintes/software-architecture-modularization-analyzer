import pandas as pd
from pathlib import Path
from pipeline.base.data_saver import DataSaver
from utils.config_loader import Config
from utils.debug_utility import debug_print
from utils.step_utility import getSimpleID


class CSVDataSaver(DataSaver):
    def __init__(self, stepID: str, filename: str, folder: str | None = None):
        config = Config()
        self.stepID = getSimpleID(stepID)

        if folder is not None:
            self.folder = folder
        else:
            self.folder = (
                config.get_csv_base() + "/" + config.get_step_subfolder(self.stepID)
            )
        self.extension = config.get_csv_extension()
        self.filename = filename

        self.filepath = Path(self.folder + "/" + f"{self.filename}" + self.extension)

        self.folder = Path(self.folder)

        self.folder.mkdir(parents=True, exist_ok=True)

    def save(self, data: pd.DataFrame | dict[str, pd.DataFrame]):
        config = Config()
        if isinstance(data, pd.DataFrame):
            debug_print(
                DataSaver.debugFlag, f"Saving DataFrame to CSV file at: {self.filepath}"
            )
            data.to_csv(self.filepath, index=False)
        else:
            for key, df in data.items():
                if key not in config.get_file_subnames(self.stepID).values():
                    raise ValueError(
                        f"Invalid key '{key}' for saving CSV. Expected one of: {list(config.get_file_subnames(self.stepID).keys())}"
                    )
                folder = (
                    config.get_csv_base() + "/" + config.get_step_subfolder(self.stepID)
                )
                filepath = Path(
                    folder + "/" + f"{self.filename}" + f"{key}" + f"{self.extension}"
                )

                debug_print(
                    DataSaver.debugFlag, f"Saving DataFrame to CSV file at: {filepath}"
                )
                df.to_csv(filepath, index=False)
