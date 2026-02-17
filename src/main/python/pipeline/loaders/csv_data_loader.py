from pathlib import Path
from pipeline.base.data_loader import DataLoader
from utils.config_loader import Config
from utils.debug_utility import debug_print
import pandas as pd

class CSVDataLoader(DataLoader):
    def __init__(self, step: str, filename: str, folder: str | None = None):
        config = Config()
        
        if folder is not None:
            self.folder = folder
        else:
            self.folder = config.csv_base() + "/" + config.step_subfolder(step)
        self.extension = config.csv_extension()
        self.filename = filename
        
        self.filepath = Path(self.folder +"/" f"{self.filename}" + self.extension)

    def load(self, filename: str | None = None) -> pd.DataFrame:
        if filename is not None:
            self.filename = filename
            self.filepath = Path(self.folder +"/"+ f"{self.filename}" + self.extension)
        if not self.filepath.exists():
            raise FileNotFoundError(f"CSV file not found: {self.filepath}")

        debug_print(DataLoader.debugFlag,f"Loading CSV file from: {self.filepath}")
        return pd.read_csv(self.filepath)
