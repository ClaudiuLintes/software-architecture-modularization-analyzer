import argparse
from pathlib import Path

from pipeline.initializers.database_init import initialize_database
from pipeline.initializers.run_init import (
    initialize_run,
    update_extracted_data_flag,
    finish_run,
)
from pipeline.argumentParser_builder import ArgumentBuilder

import utils.debug_utility

from utils.config_loader import Config

from pipeline.externalRunners.java_runner import JavaDependencyExtractorRunner

from pipeline.pipeline_controller import PipelineController

from pipeline.pipeline_builder import add_clustering_steps, add_preprocessing_steps


def get_save_flags(args: argparse.Namespace):
    # Default Mode -> Save only cluster data at the end
    savePreprocessData = False
    saveClusterData = True
    saveClusterResults = True

    # Calibration Mode -> Save only modularity scores at the end
    if args.calibration_mode:
        savePreprocessData = False
        saveClusterData = True
        saveClusterResults = False

    # Integrity Mode -> Do not save anything (outside of the possible extracted data by running the extractor)
    elif args.integrity_checker_mode:
        savePreprocessData = False
        saveClusterData = False
        saveClusterResults = False

    elif args.maintanance_mode:
        savePreprocessData = True
        saveClusterData = True
        saveClusterResults = True

    # Maintanance Mode -> Save everything for maintanance and analysis

    return savePreprocessData, saveClusterData, saveClusterResults


def add_pipeline_steps(
    pipeline: PipelineController,
    fileName: str,
    fileType: str,
    runID: int,
    startingSeed: int,
    numberOfSeeds: int,
    savePreprocessData: bool = False,
    saveCleanData: bool = False,
    saveClusterData: bool = True,
    saveClusterResults: bool = True,
    loadFromPreviousStep: bool = True,
):
    pipeline = add_preprocessing_steps(
        pipeline=pipeline,
        fileName=fileName,
        fileType=fileType,
        runID=runID,
        savePreprocessData=savePreprocessData,
        saveCleanData=saveCleanData,
        loadFromPreviousStep=loadFromPreviousStep,
    )
    pipeline = add_clustering_steps(
        pipeline=pipeline,
        fileName=fileName,
        fileType=fileType,
        runID=runID,
        startingSeed=startingSeed,
        numberOfSeeds=numberOfSeeds,
        saveClusterData=saveClusterData,
        saveClusterResults=saveClusterResults,
        loadFromPreviousStep=loadFromPreviousStep,
    )
    return pipeline


def main():
    config = Config()

    argumentBuilder = ArgumentBuilder()

    args = argumentBuilder.get_arguments()

    fileType = Path(args.filePath).suffix.lstrip(".")

    fileName = Path(args.filePath).stem

    args.filePath = argumentBuilder.get_file_with_version(
        fileName=fileName, fileType=fileType
    )

    if fileType not in config.get_supported_input_file_types():
        print(
            f"Unsupported file type: {fileType}. Supported types are: {config.get_supported_input_file_types()}"
        )
        return

    utils.debug_utility.DEBUG = args.debug

    print("==================================")
    print("Pipeline started with the following parameters:")
    print(f"File to process: {args.filePath}")
    print(f"File type: {fileType}")
    print(f"Starting seed: {args.starting_seed}")
    print(f"Number of seeds: {args.num_seeds}")
    print(f"Split threshold: {args.split_threshold}")
    print(f"Debug mode: {args.debug}")
    print(f"Run Extractor: {args.run_extractor}")
    print(f"Calibartion Mode: {args.calibration_mode}")
    print(f"Integrity Checker Mode: {args.integrity_checker_mode}")
    print(f"Maintanance Mode: {args.maintanance_mode}")
    print("==================================")

    if utils.debug_utility.DEBUG:
        print("Debug mode enabled. Detailed logging will be shown.")

    initialize_database()

    pipeline = PipelineController()

    user_parameters = argumentBuilder.get_user_parameter_dictionary(args)

    runID, hasExtractedData = initialize_run(user_parameters, filename=args.filePath)

    print(f"Run ID = [{runID}]")

    if hasExtractedData is False or args.run_extractor is True:
        dependencyExtractor = JavaDependencyExtractorRunner(
            inputFile=args.filePath, runID=runID
        )

        dependencyExtractor.run()

        update_extracted_data_flag(run_id=runID)

    savePreprocessData, saveClusterData, saveClusterResults = get_save_flags(args=args)

    pipeline = add_pipeline_steps(
        pipeline=pipeline,
        fileName=fileName,
        fileType=fileType,
        runID=runID,
        startingSeed=args.starting_seed,
        numberOfSeeds=args.num_seeds,
        savePreprocessData=savePreprocessData,
        saveClusterData=saveClusterData,
        saveClusterResults=saveClusterResults,
        loadFromPreviousStep=True,
        saveCleanData=args.store_clean,
    )

    pipeline.run_pipeline()
    pipeline.run_clustering(args=args)

    finish_run(run_id=runID)


if __name__ == "__main__":
    main()
