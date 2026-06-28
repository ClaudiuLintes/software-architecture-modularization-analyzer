import json
import sqlite3
from pathlib import Path
from utils.paths import RUN_PARAMETERS_PATH, DATABASE_PATH
from utils.config_loader import Config


class RunConfig:
    def __init__(
        self, run_id: int | None = None, path: Path = Path(RUN_PARAMETERS_PATH)
    ):
        self.config = Config()
        self.run_id = run_id
        table_name = self.config.get_table_name_from_table_alias("pipeline_runs")

        with open(path, "r") as f:
            self.data = json.load(f)

        if self.run_id is not None:
            self.connection = sqlite3.connect(DATABASE_PATH, timeout=60)
            cursor = self.connection.cursor()
            cursor.execute(
                f"SELECT parameters_json FROM {table_name} WHERE run_id = ? ORDER BY date_ran DESC LIMIT 1",
                (self.run_id,),
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError(
                    f"No run configuration found in database for run_id: {self.run_id}"
                )
            if row[0] is not None:
                database_parameters = json.loads(row[0])
                self.data = self.data | database_parameters

    def getAll(self):
        return self.data

    def getDependencyScoreWeights(self):
        return self.data.get("dependencyScoreWeights", {})

    def getUniqueMethodsScoreMultiplier(self):
        return self.data["multipliers"].get("uniqueMethodsScoreMultiplier", 1)

    def getUniqueClassesScoreMultiplier(self):
        return self.data["multipliers"].get("uniqueClassesScoreMultiplier", 1)

    def getDependencyTypeScores(self):
        return self.data.get("dependencyTypeScores", {})

    def getDoScoreDependencyTypes(self):
        return self.data.get("doScoreDependencyTypes", True)

    def getClassNameBonus(self, className):
        bonusWeight = self.data["classNameBonus"].get("default", 1.0)
        if (
            "$" in className
            and not className.split(".")[-1].startswith("$")
            and "$$" not in className
        ):
            bonusWeight = self.data["classNameBonus"].get("innerClass", 1.5)
        elif "[" in className or "]" in className:
            bonusWeight = self.data["classNameBonus"].get("arrayClass", 1.2)
        return bonusWeight

    def getRemovedValuesThreshold(self):
        return self.data.get("removedValuesThreshold", 0.1)
