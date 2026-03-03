import json
import pandas as pd
import pandera as pa
from pathlib import Path
from pandera.pandas import Column, DataFrameSchema
from utils.debug_utility import debug_print


class DataValidationUtility:
    data_type_map = {
        "int": pa.Int,
        "string": pa.String,
        "float": pa.Float,
        "bool": pa.Bool,
    }

    debugFlag = "DataValidation"

    def __init__(
        self, path: Path = Path("../resources/configs/python/dataframeSchema.json")
    ):
        with open(path, "r") as f:
            self.data = json.load(f)

    def _get_schema(self, data, strict=False):
        columns = {}
        for column_name, column_info in data["Columns"].items():
            column_type = self.data_type_map[column_info["type"]]
            nullable = column_info.get("nullable", True)
            columns[column_name] = Column(column_type, nullable=nullable)
        return DataFrameSchema(columns, strict=strict)

    def validateDataframe(self, dataframe: pd.DataFrame, dataframeID: str | None):
        if dataframeID is None:
            raise ValueError("Dataframe identifier is missing ! [Dataframe Validation]")
        schemaTable = self.data.get("dataframes", {}).get(dataframeID)

        if schemaTable is None:
            raise ValueError(
                f"Dataframe identifier {dataframeID} wasn't found in the dataframeSchema.json ! [Dataframe Validation]"
            )

        schema = self._get_schema(schemaTable, strict=True)

        validatedDataframe = schema.validate(dataframe)

        debug_print(self.debugFlag, f"Dataframe {dataframeID} succesfully validated.")

        return validatedDataframe
