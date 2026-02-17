from pathlib import Path
from pipeline.base.data_saver import DataSaver
import pandas as pd
from utils.config_loader import Config
from utils.debug_utility import debug_print

class CSVDataSaver(DataSaver):
    def __init__(self, step: str, filename: str, folder: str | None = None):
        config = Config()
        
        if folder is not None:
            self.folder = folder
        else:
            self.folder = config.csv_base() + "/" + config.step_subfolder(step)
        self.extension = config.csv_extension()
        self.filename = filename
        
        self.filepath = Path(self.folder + "/" + f"{self.filename}" + self.extension)
        
        self.folder = Path(self.folder)

        self.folder.mkdir(parents=True, exist_ok=True)

    def save(self, df: pd.DataFrame):
        debug_print(DataSaver.debugFlag,f"Saving CSV file to: {self.filepath}")
        df.to_csv(self.filepath, index=False)
