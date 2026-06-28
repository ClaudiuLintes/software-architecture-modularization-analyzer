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
    "--starting_seed",
    "-s_seed",
    type=int,
    default=1,
    dest="startingSeed",
    help="Starting seed for clustering algorithms",
)
parser.add_argument(
    "--num_seeds",
    "-n_seeds",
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

args = parser.parse_args()


def generate_calibration_scenarios(file_name, starting_seed, number_of_seeds):
    thresholds = ["0.1", "0.2", "0.3", "0.4", "0.5"]
    multipliers = [["1.0", "2.0"], ["3.0", "5.0"], ["3.0", "9.0"]]
    weights = [
        ["1.0", "0.25", "0.25"],
        ["1.0", "0.5", "0.25"],
        ["1.0", "0.25", "0"],
        ["1.0", "0.5", "0"],
        ["1.0", "0.1", "0"],
    ]
    scores = [
        ["1.0", "1.0", "1.0", "1.0", "1.0"],
        ["2.0", "2.0", "3.0", "5.0", "10.0"],
        ["1.0", "1.0", "3.0", "10.0", "15.0"],
    ]
    bonus = [["1.0", "1.0", "1.0"], ["1.5", "1.2", "1.0"], ["2.5", "2.0", "1.0"]]

    parameter_sets = []

    matrix_combinations = itertools.product(
        thresholds, multipliers, weights, scores, bonus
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


parametersSets = generate_calibration_scenarios(
    args.fileName, args.startingSeed, args.numberOfSeeds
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

print("\n===Pipeline=Parallel=Execution=Results===")
# for result in results:
# print(result)
