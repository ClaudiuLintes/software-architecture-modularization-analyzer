import pandas as pd
from pathlib import Path
from pipeline.base.data_loader import DataLoader
from utils.config_loader import Config
from utils.debug_utility import debug_print
from utils.step_utility import getSimpleIDList


class CSVDataLoader(DataLoader):
    def __init__(
        self,
        stepIDs: str | list[str],
        filename: str,
        runID: int,
        folder: str | None = None,
        filetype: str | None = None,
    ):
        config = Config()
        self.filepaths = {}
        self.filename = filename
        stepIDs = getSimpleIDList(stepIDs)
        if isinstance(stepIDs, str):
            stepIDs = [stepIDs]
        debug_print(
            DataLoader.debugFlag,
            f"Initializing CSVDataLoader with stepIDs: {stepIDs} and filename: {filename}",
        )
        for stepID in stepIDs:
            if folder is not None:
                self.folder = folder
            else:
                self.folder = (
                    config.get_csv_base() + "/" + config.get_step_subfolder(stepID)
                )
            self.extension = config.get_csv_extension()
            if config.get_file_subnames(stepID) is not None:
                filesubnames = config.get_file_subnames(stepID)
                for file_key, filesubname in filesubnames.items():
                    filepath = Path(
                        self.folder
                        + "/"
                        + f"{self.filename}"
                        + f"{filesubname}"
                        + self.extension
                    )
                    self.filepaths[file_key] = filepath
            else:
                filepath = Path(self.folder + "/" + f"{self.filename}" + self.extension)
                self.filepaths[config.get_step_subfolder(stepID)] = filepath

    def load(self) -> pd.DataFrame | dict[str, pd.DataFrame]:
        dataFrames = {}
        for key, filepath in self.filepaths.items():
            debug_print(
                DataLoader.debugFlag,
                f"Loading CSV file from: {filepath} into DataFrame with key: {key}",
            )
            df = pd.read_csv(filepath)
            dataFrames[key] = df
        return dataFrames
