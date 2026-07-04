from pathlib import Path
import subprocess
import itertools
import pandas as pd
from tqdm.auto import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed

from utils.paths import PYTHON_MAIN_PATH
from utils.refinement_utility import (
    get_best_run_cluster_dataframe_from_database,
    get_best_run_from_database,
    get_cluster_id_package_map_from_database,
    calculate_mojofm,
    clean_database,
    get_purity_index_mean,
    generate_cluster_package_names,
    output_refactoring_report,
)
from pipeline.argumentParser_builder import ArgumentBuilder

import sys
import argparse

parser = argparse.ArgumentParser(description="Run Pipeline Parallel Execution")

parser.add_argument(
    "--file",
    "-f",
    type=str,
    required=True,
    dest="fileName",
    help="Name of the file to process",
)
parser.add_argument(
    "--starting-seed",
    "-s-seed",
    type=int,
    default=1,
    dest="startingSeed",
    help="Starting seed for clustering algorithms",
)
parser.add_argument(
    "--num-seeds",
    "-n-seeds",
    type=int,
    default=1,
    dest="numberOfSeeds",
    help="Number of seeds to run for clustering algorithms",
)

parser.add_argument(
    "--debug",
    action="store_true",
    help="Turn on debug mode",
)

parser.add_argument(
    "--fast-mode",
    "-fm",
    action="store_true",
    help="Run pipeline in fast mode (only the first scenario (best) scenario will be executed, skipping sub-calibration phase)",
)

args = parser.parse_args()


def generate_calibration_scenarios(
    file_name,
    starting_seed,
    number_of_seeds,
    dict_of_parameters,
    calibration_mode=True,
):

    parameter_sets = []

    matrix_combinations = itertools.product(
        dict_of_parameters["thresholds"],
        dict_of_parameters["multipliers"],
        dict_of_parameters["weights"],
        dict_of_parameters["scores"],
        dict_of_parameters["bonus"],
    )

    for threshold, multiplier, weight, score, bonus in matrix_combinations:
        scenario = [
            "--file",
            str(file_name),
            "--starting-seed",
            str(starting_seed),
            "--num-seeds",
            str(number_of_seeds),
            "-s-thresh",
            str(threshold),
            "--mult-methods",
            str(multiplier[0]),
            "--mult-classes",
            str(multiplier[1]),
            "--weight-inbound",
            str(weight[0]),
            "--weight-outbound",
            str(weight[1]),
            "--weight-self",
            str(weight[2]),
            "--score-lambda",
            str(score[0]),
            "--score-field",
            str(score[1]),
            "--score-method",
            str(score[2]),
            "--score-constructor",
            str(score[3]),
            "--score-extends",
            str(score[4]),
            "--bonus-inner",
            str(bonus[0]),
            "--bonus-array",
            str(bonus[1]),
            "--bonus-default",
            str(bonus[2]),
        ]
        if calibration_mode:
            scenario.append("--calibration-mode")

        parameter_sets.append(scenario)
    print(f"Generated {len(parameter_sets)} scenarios")

    return parameter_sets, len(parameter_sets)


calibrated_parameters = {}

calibrated_parameters["thresholds"] = ["0.05", "0.25"]
calibrated_parameters["multipliers"] = [["1.0", "1.5"]]
calibrated_parameters["weights"] = [
    ["1.0", "0", "0"],
]
calibrated_parameters["scores"] = [
    ["1.0", "1.0", "3.0", "10.0", "15.0"],
    ["1.0", "1.0", "5.0", "15.0", "20.0"],
]
calibrated_parameters["bonus"] = [
    ["3.0", "1.0", "5.0"],
    ["1.0", "1.0", "1.0"],
]

best_parameters = {
    "thresholds": ["0.05"],
    "multipliers": [["1.0", "1.5"]],
    "weights": [["1.0", "0", "0"]],
    "scores": [["1.0", "1.0", "3.0", "10.0", "15.0"]],
    "bonus": [["3.0", "1.0", "5.0"]],
}

if args.fast_mode:
    calibrated_parameters = best_parameters
    print("Running in fast mode...")
    print("Skipping Sub-Calibration...")
else:
    print("Running Sub-Calibration...")

parametersSets, numberOfScenarios = generate_calibration_scenarios(
    args.fileName,
    args.startingSeed,
    args.numberOfSeeds,
    calibrated_parameters,
    calibration_mode=False,
)


def run_pipeline_instance(args_list):
    command = [sys.executable, "-u", str(PYTHON_MAIN_PATH)] + args_list

    if args.debug:
        print(f"Started pipeline instance with command {' '.join(command)}")

    process = subprocess.run(
        command,
        stdout=subprocess.DEVNULL,
    )

    if process.returncode == 0:
        return f"Pipeline instance finished successfuly"
    else:
        return f"Pipeline instance crashed with exit code {process.returncode}"


results = []

with ThreadPoolExecutor(max_workers=4) as executor:
    allTasks = {
        executor.submit(run_pipeline_instance, scenario): scenario
        for scenario in parametersSets
    }

    for task in tqdm(
        as_completed(allTasks),
        total=len(allTasks),
        desc="Processing Scenarios",
        leave=True,
        unit="scenario",
    ):
        try:
            result = task.result()
            results.append(result)
        except Exception as e:
            results.append(f"Instance generated an exception: {e}")

argumentBuilder = ArgumentBuilder()

filename = argumentBuilder.get_file_with_version(
    fileName=Path(args.fileName).stem, fileType="jar"
)

best_run = get_best_run_from_database(
    numberOfLastRuns=numberOfScenarios, input_file=filename
)

best_run_id = best_run["run_id"].item()
best_cluster_algorithm = best_run["cluster_algorithm"].item()
best_cluster_mode = best_run["cluster_graph_mode"].item()
best_seed = best_run["seed"].item()

best_run_dataframe = get_best_run_cluster_dataframe_from_database(
    run_id=best_run_id,
    input_file=filename,
    cluster_algorithm=best_cluster_algorithm,
    cluster_mode=best_cluster_mode,
    seed=best_seed,
)

package_dictionary = get_cluster_id_package_map_from_database(input_file=filename)

best_run_dataframe["package_name"] = best_run_dataframe["default_cluster_id"].map(
    package_dictionary
)

best_run_dataframe["package_name"] = (
    best_run_dataframe["package_name"].replace("", pd.NA).fillna("default.package")
)

best_run_dataframe["cluster_name"] = (
    best_cluster_algorithm
    + ".Cluster."
    + best_run_dataframe["calibrated_cluster_id"].astype(str)
)

mojofm_result = calculate_mojofm(dataframe=best_run_dataframe, debug=args.debug)

clean_database(numberOfRuns=numberOfScenarios, debug=args.debug)

package_cluster_relation_matrix = pd.crosstab(
    best_run_dataframe["package_name"], best_run_dataframe["cluster_name"]
)

cluster_purity_mean = get_purity_index_mean(
    package_cluster_relation_matrix=package_cluster_relation_matrix,
)

cluster_to_package_map, merged_packages_registry = generate_cluster_package_names(
    package_cluster_relation_matrix=package_cluster_relation_matrix
)

best_run_dataframe["suggested_package_name"] = best_run_dataframe["cluster_name"].map(
    cluster_to_package_map
)
best_run_dataframe["suggested_package_name"] = best_run_dataframe[
    "suggested_package_name"
].fillna("UnknownPackage")

information_dictionary = {}
information_dictionary["Software_System_Analyzed"] = str(
    best_run_dataframe["input_file"].iloc[0]
)
information_dictionary["Scenarios_Tried_For_Refining"] = str(numberOfScenarios)
information_dictionary["Cluster_Algorithm_Used"] = str(
    best_run_dataframe["cluster_algorithm"].iloc[0]
)
information_dictionary["Cluster_Graphing_Mode_Used"] = str(
    best_run_dataframe["cluster_graph_mode"].iloc[0]
)
information_dictionary["Cluster_Seed_Used"] = str(best_run_dataframe["seed"].iloc[0])
information_dictionary["Number_Of_Packages"] = str(len(package_cluster_relation_matrix))
information_dictionary["Number_Of_Clusters"] = str(
    len(package_cluster_relation_matrix.columns)
)

information_dictionary["Modularization_Quality_Score"] = str(
    best_run_dataframe["modularity_score"].iloc[0]
)
information_dictionary["MojoFM_Score"] = str(mojofm_result)
information_dictionary["General_Cluster_Purity_Mean"] = str(cluster_purity_mean)
information_dictionary["Parameter_Scenario_Used"] = str(
    best_run_dataframe["parameters_json"].iloc[0]
)

output_refactoring_report(
    best_run_dataframe=best_run_dataframe,
    merged_packages_registry=merged_packages_registry,
    information_dictionary=information_dictionary,
)

print(best_run)

print(f"Modularity Score: {best_run_dataframe["modularity_score"].iloc[0]}")

print(f"MojoFM result for best run: {mojofm_result}")

print(f"General Cluster Purity Mean: {cluster_purity_mean}")

# print("\n===Pipeline=Parallel=Execution=Results===")
# for result in results:
# print(result)
