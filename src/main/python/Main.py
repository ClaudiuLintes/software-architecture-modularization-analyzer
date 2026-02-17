from pipeline.pipeline_controller import PipelineController
from pipeline.steps.class_scoring_step import ClassScoringStep
from pipeline.steps.graph_data_step import DataGraphingStep
from pipeline.loaders.csv_data_loader import CSVDataLoader
from pipeline.savers.csv_data_saver import CSVDataSaver

pipeline = PipelineController()

fileName = "dependency-finder"

pipeline.add_step(
    ClassScoringStep(
        dataLoaderCLass=CSVDataLoader, 
        dataSaverClass=CSVDataSaver, 
        originalFileName=fileName,
        step="step1",
        previous_step="step0"
    )
)

pipeline.add_step(
    DataGraphingStep(
        dataLoaderCLass=CSVDataLoader, 
        dataSaverClass=CSVDataSaver, 
        originalFileName=fileName,
        step="step2",
        previous_step="step0"
    )
)

pipeline.run()