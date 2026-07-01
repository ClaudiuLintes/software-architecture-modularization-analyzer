import os
import time
import subprocess
import itertools
from concurrent.futures import ThreadPoolExecutor

from utils.paths import PYTHON_MAIN_PATH

import sys
import argparse

from pipeline.argumentParser_builder import ArgumentBuilder

parser = argparse.ArgumentParser(description="Run Pipeline Integrity Check Execution")

parser.add_argument(
    "--file",
    "-f",
    type=str,
    dest="fileName",
    help="Name of the file to process",
)
parser.add_argument(
    "--starting-seed",
    "-s-seed",
    type=int,
    default=1,
    help="Starting seed for clustering algorithms",
)
parser.add_argument(
    "--num-seeds",
    "-n-seeds",
    type=int,
    default=1,
    help="Number of seeds to run for clustering algorithms",
)

parser.add_argument(
    "--run-only-provided-file",
    "-rpf",
    action="store_true",
    help="Run Integrity check only on the provided file",
)

args = parser.parse_args()

argumentBuilder = ArgumentBuilder()
split_threshold = 0.9
fileType = "jar"
testFileLists = argumentBuilder.get_all_test_file_simplenames(fileType="jar")

parameter_list = []

if not args.run_only_provided_file:
    for testFilename in testFileLists:
        parameter_list.append(
            f"--file {testFilename}.{fileType} --starting-seed {args.starting_seed} --num-seeds {args.num_seeds} --split-threshold {split_threshold} -icm"
        )

if args.fileName:
    parameter_list.append(
        f"--file {args.fileName} --starting-seed {args.starting_seed} --num-seeds {args.num_seeds} --split-threshold {split_threshold} -icm"
    )


def clear_screen():
    # Windows (Command Prompt/PowerShell)
    if os.name == "nt":
        os.system("cls")
    # 'posix' macOS and Linux terminals
    else:
        os.system("clear")


def run_pipeline_instance(args_string):
    args_list = args_string.split()
    command = [sys.executable, "-u", str(PYTHON_MAIN_PATH)] + args_list
    print(f"Started pipeline instance with command {' '.join(command)}")

    process = subprocess.run(command)

    time.sleep(5)
    clear_screen()

    if process.returncode == 0:
        return f"Pipeline instance finished successfuly"
    else:
        return f"Pipeline instance crashed with exit code {process.returncode}"


with ThreadPoolExecutor(max_workers=1) as executor:
    results = list(executor.map(run_pipeline_instance, parameter_list))

print("\n===Pipeline=Integrity=Check=Execution=Results===")
for result in results:
    print(result)
