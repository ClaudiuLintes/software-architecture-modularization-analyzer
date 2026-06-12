import sqlite3
import json
import pandas as pd

from utils.config_loader import Config
from utils.run_parameters_utility import RunConfig
from utils.paths import DATABASE_PATH


def getJsonParameters(user_parameters: dict):
    runConfig = RunConfig()
    json_parameters = runConfig.getAll()
    final_parameters = json_parameters | user_parameters
    return final_parameters


def initialize_run(
    user_parameters: dict, filename: str, run_id: int | None = None
) -> int:
    config = Config()
    connection = sqlite3.connect(DATABASE_PATH, timeout=60)
    cursor = connection.cursor()

    final_parameters = getJsonParameters(user_parameters)

    table_name = config.get_table_name_from_table_alias("pipeline_runs")
    if run_id is not None:
        cursor.execute(
            f"INSERT INTO {table_name} (run_id,input_file,status,parameters_json) VALUES (?,?,?,?)",
            (run_id, filename, "IN_PROGRESS", json.dumps(final_parameters)),
        )
    else:
        cursor.execute(
            f"INSERT INTO {table_name} (input_file,status,parameters_json) VALUES (?,?,?)",
            (filename, "IN_PROGRESS", json.dumps(final_parameters)),
        )
        run_id = cursor.lastrowid

    connection.commit()
    connection.close()
    return run_id


def finish_run(run_id):
    config = Config()
    connection = sqlite3.connect(DATABASE_PATH, timeout=60)
    cursor = connection.cursor()
    table_name = config.get_table_name_from_table_alias("pipeline_runs")
    cursor.execute(
        f"UPDATE {table_name} SET status = ? WHERE run_id = ?", ("COMPLETED", run_id)
    )
    connection.commit()
    connection.close()
    print("Succesfully finished run {run_id}.")
