import subprocess
import itertools
from tqdm.auto import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed

from utils.paths import PYTHON_MAIN_PATH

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
    default=10,
    dest="numberOfSeeds",
    help="Number of seeds to run for clustering algorithms",
)

parser.add_argument(
    "--debug",
    action="store_true",
    help="Turn on debug mode",
)

calibrationSet = parser.add_mutually_exclusive_group(required=True)
calibrationSet.add_argument(
    "--calibration-set-one", "-c1", action="store_true", help="Use calibration set one"
)
calibrationSet.add_argument(
    "--calibration-set-two", "-c2", action="store_true", help="Use calibration set two"
)

args = parser.parse_args()


def generate_calibration_scenarios(
    file_name, starting_seed, number_of_seeds, dict_of_parameters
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
            "--calibration-mode",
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

        parameter_sets.append(scenario)
    print(f"Generated {len(parameter_sets)} scenarios")

    return parameter_sets


calibration_one = {}

calibration_one["thresholds"] = ["0.1", "0.2", "0.3", "0.4", "0.5"]
calibration_one["multipliers"] = [["1.0", "2.0"], ["3.0", "5.0"], ["3.0", "9.0"]]
calibration_one["weights"] = [
    ["1.0", "0.25", "0.25"],
    ["1.0", "0.5", "0.25"],
    ["1.0", "0.25", "0"],
    ["1.0", "0.5", "0"],
    ["1.0", "0.1", "0"],
]
calibration_one["scores"] = [
    ["1.0", "1.0", "1.0", "1.0", "1.0"],
    ["2.0", "2.0", "3.0", "5.0", "10.0"],
    ["1.0", "1.0", "3.0", "10.0", "15.0"],
]
calibration_one["bonus"] = [
    ["1.0", "1.0", "1.0"],
    ["1.5", "1.2", "1.0"],
    ["2.5", "2.0", "1.0"],
]

calibration_two = {}

calibration_two["thresholds"] = ["0.05", "0.15", "0.25", "0.35"]
calibration_two["multipliers"] = [
    ["1.0", "1.0"],
    ["2.0", "1.0"],
    ["1.0", "1.5"],
    ["1.0", "5.0"],
]
calibration_two["weights"] = [
    ["1.0", "0", "0"],
    ["1.0", "0.1", "0"],
    ["1.0", "0.5", "0"],
]
calibration_two["scores"] = [
    ["1.0", "1.0", "1.0", "1.0", "1.0"],
    ["1.0", "1.0", "3.0", "10.0", "15.0"],
    ["1.0", "1.0", "5.0", "15.0", "20.0"],
    ["1.0", "1.0", "10.0", "20.0", "30.0"],
]
calibration_two["bonus"] = [
    ["1.0", "1.0", "1.0"],
    ["2.5", "2.0", "1.0"],
    ["3.0", "2.5", "1.0"],
    ["5.0", "3.0", "1.0"],
]

if args.calibration_set_one:
    parametersSets = generate_calibration_scenarios(
        args.fileName, args.startingSeed, args.numberOfSeeds, calibration_one
    )
elif args.calibration_set_two:
    parametersSets = generate_calibration_scenarios(
        args.fileName, args.startingSeed, args.numberOfSeeds, calibration_two
    )
else:
    raise ValueError("No calibration set selected")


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

print("Running calibration scenarios...")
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

# print("\n===Pipeline=Parallel=Execution=Results===")
# for result in results:
# print(result)
