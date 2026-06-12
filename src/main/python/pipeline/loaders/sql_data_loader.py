import pandas as pd
import sqlite3
from pathlib import Path
from pipeline.base.data_loader import DataLoader
from utils.config_loader import Config
from utils.debug_utility import debug_print
from utils.step_utility import getSimpleIDList
from utils.paths import DATABASE_PATH
from pipeline.argumentParser_builder import ArgumentBuilder


class SQLDataLoader(DataLoader):
    def __init__(
        self,
        stepIDs: str | list[str],
        filename: str,
        filetype: str,
        runID: int,
        folder: str | None = None,
    ):

        self.config = Config()
        self.filename = filename
        self.filetype = filetype
        self.runID = runID
        self.originRunID = None
        self.statements = {}
        self.statementsSplitValues = {}
        stepIDs = getSimpleIDList(stepIDs)
        if isinstance(stepIDs, str):
            stepIDs = [stepIDs]
        debug_print(
            DataLoader.debugFlag,
            f"Initializing SQLDataLoader with stepIDs: {stepIDs} and filename: {filename}",
        )
        for stepID in stepIDs:
            dataframeIds = self.config.get_step_dataframe_list(stepID=stepID)
            for dataframeId in dataframeIds:
                table_dict = self.config.get_table_dict_from_dataframe(
                    stepID=stepID, dataframeID=dataframeId
                )
                if dataframeId in self.statements:
                    raise ValueError(
                        f"Error in SQLDataLoader, found steps {stepIDs} that have duplicated dataframeIDs {dataframeIds}"
                    )
                if table_dict["split_column"] is None:
                    self.statements[dataframeId] = (
                        f"SELECT * FROM {table_dict['table_name']} WHERE run_id = ?"
                    )
                else:
                    self.statements[dataframeId] = (
                        f"SELECT * FROM {table_dict['table_name']} WHERE run_id = ? AND {table_dict['split_column']} = ?"
                    )
                self.statementsSplitValues[dataframeId] = table_dict["split_value"]

    def getLatestRunIDForFile(self):
        table_name = self.config.get_table_name_from_table_alias("pipeline_runs")
        statement = f"SELECT * FROM {table_name} WHERE input_file = ? and has_extracted_data = ? ORDER BY date_ran DESC LIMIT 1"
        connection = sqlite3.connect(DATABASE_PATH, timeout=60)

        argumentBuilder = ArgumentBuilder()
        database_input_file = argumentBuilder.get_file_with_version(
            self.filename, self.filetype
        )
        dataframe = pd.read_sql_query(
            statement, connection, params=(database_input_file, True)
        )

        self.originRunID = dataframe["run_id"].item()
        connection.close()
        return self.originRunID

    def load(self) -> pd.DataFrame | dict[str, pd.DataFrame]:
        connection = sqlite3.connect(DATABASE_PATH, timeout=60)
        dataFrames = {}
        for key, query in self.statements.items():
            splitValues = self.statementsSplitValues[key]
            if splitValues is None:
                debug_print(
                    DataLoader.debugFlag,
                    f"Loading Table from: {DATABASE_PATH} into DataFrame with key: {key}\n  With Statement: {query} \n And Parameters ?1={self.runID}",
                )
                dataFrames[key] = pd.read_sql_query(
                    query, connection, params=(self.runID,)
                )
                if len(dataFrames[key]) == 0:
                    latestRunID = self.getLatestRunIDForFile()
                    debug_print(
                        DataLoader.debugFlag,
                        f"Loading Table from: {DATABASE_PATH} into DataFrame with key: {key}\n  With Statement: {query} \n And Parameters ?1={latestRunID}",
                    )
                    dataFrames[key] = pd.read_sql_query(
                        query, connection, params=(latestRunID,)
                    )
            else:
                debug_print(
                    DataLoader.debugFlag,
                    f"Loading Table from: {DATABASE_PATH} into DataFrame with key: {key}\n  With Statement: {query} \n And Parameters ?1={self.runID}, ?2={splitValues}",
                )
                dataFrames[key] = pd.read_sql_query(
                    query, connection, params=(self.runID, splitValues)
                )
                if len(dataFrames[key]) == 0:
                    latestRunID = self.getLatestRunIDForFile()
                    debug_print(
                        DataLoader.debugFlag,
                        f"Loading Table from: {DATABASE_PATH} into DataFrame with key: {key}\n  With Statement: {query} \n And Parameters ?1={latestRunID}, ?2={splitValues}",
                    )
                    dataFrames[key] = pd.read_sql_query(
                        query, connection, params=(latestRunID, splitValues)
                    )
        connection.close()
        return dataFrames
