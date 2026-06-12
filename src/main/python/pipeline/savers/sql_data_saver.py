import pandas as pd
import sqlite3
from utils.paths import DATABASE_PATH
from pathlib import Path
from pipeline.base.data_saver import DataSaver
from utils.config_loader import Config
from utils.debug_utility import debug_print
from utils.step_utility import getSimpleID


class SQLDataSaver(DataSaver):
    def __init__(self, stepID: str, filename: str):
        self.stepID = getSimpleID(stepID)
        self.filename = filename
        self.config = Config()

    def save(self, data: pd.DataFrame | dict[str, pd.DataFrame]):
        data_dict = {}
        if isinstance(data, pd.DataFrame):
            data_dict[
                next(iter(self.config.get_step_dataframe_list(stepID=self.stepID)))
            ] = data
        else:
            data_dict = data

        connection = sqlite3.connect(DATABASE_PATH, timeout=60)
        for dataframe_id, df in data_dict.items():
            table_dict = self.config.get_table_dict_from_dataframe(
                stepID=self.stepID, dataframeID=dataframe_id
            )
            table_name = table_dict["table_name"]

            debug_print(
                DataSaver.debugFlag,
                f"Saving DataFrame with key '{dataframe_id}' to table '{table_name}' in {DATABASE_PATH}",
            )

            df.to_sql(name=table_name, con=connection, if_exists="append", index=False)
        connection.close()
