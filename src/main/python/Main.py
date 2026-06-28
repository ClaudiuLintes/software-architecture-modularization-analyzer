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


def add_pipeline_steps(
    pipeline: PipelineController,
    fileName: str,
    fileType: str,
    runID: int,
    startingSeed: int,
    numberOfSeeds: int,
    savePreprocessData: bool = False,
    loadFromPreviousStep: bool = True,
):
    pipeline = add_preprocessing_steps(
        pipeline=pipeline,
        fileName=fileName,
        fileType=fileType,
        runID=runID,
        savePreprocessData=savePreprocessData,
        loadFromPreviousStep=loadFromPreviousStep,
    )
    pipeline = add_clustering_steps(
        pipeline=pipeline,
        fileName=fileName,
        fileType=fileType,
        runID=runID,
        startingSeed=startingSeed,
        numberOfSeeds=numberOfSeeds,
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
    print("==================================")

    if utils.debug_utility.DEBUG:
        print("Debug mode enabled. Detailed logging will be shown.")

    initialize_database()

    pipeline = PipelineController()

    user_parameters = argumentBuilder.get_user_parameter_dictionary(args)

    runID, hasExtractedData = initialize_run(user_parameters, filename=args.filePath)

    print(f"Run ID = [{runID}]")

    if hasExtractedData is False or args.runExtractor is True:
        dependencyExtractor = JavaDependencyExtractorRunner(
            inputFile=args.filePath, runID=runID
        )

        dependencyExtractor.run()

        update_extracted_data_flag(run_id=runID)

    pipeline = add_pipeline_steps(
        pipeline=pipeline,
        fileName=fileName,
        fileType=fileType,
        runID=runID,
        startingSeed=args.starting_seed,
        numberOfSeeds=args.num_seeds,
        savePreprocessData=True,
        loadFromPreviousStep=True,
    )

    pipeline.run_pipeline()
    pipeline.run_clustering()

    finish_run(run_id=runID)


if __name__ == "__main__":
    main()
