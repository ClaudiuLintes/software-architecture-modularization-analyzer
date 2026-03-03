from pipeline.base.pipeline_step import PipelineStep
from utils.debug_utility import debug_print
from utils.step_utility import getSimpleID, getSimpleIDList
from utils.data_validation_utility import DataValidationUtility
import pandas as pd


class DataValidationStep(PipelineStep):
    debugFlag = "DataValidationStep"

    def __init__(
        self,
        dataLoaderCLass,
        dataSaverClass,
        originalFileName,
        stepID: str = "DataValidationStep-0",
        stepInputsIDs: list[str] = ["DependencyExtractor-0"],
    ):
        self.fileName = originalFileName
        self.data_loader = dataLoaderCLass(
            stepIDs=stepInputsIDs, filename=self.fileName
        )
        self.data_saver = dataSaverClass(stepID=stepID, filename=originalFileName)
        self.stepID = getSimpleID(self, stepID)
        self.stepInputsIDs = getSimpleIDList(self, stepInputsIDs)

    def validateDataframes(self, dataframes: dict[str, pd.DataFrame]):
        dataValidator = DataValidationUtility()

        for currentDFkey, currentDF in dataframes.items():
            dataValidator.validateDataframe(
                dataframe=currentDF, dataframeID=currentDFkey
            )

    def run(self, data, saveResults=False, loadFromPreviousStep=False):
        dependencies = {}
        if data is not None and loadFromPreviousStep:
            dependencies = data
        else:
            dependencies = self.data_loader.load()

        if dependencies is None:
            raise ValueError("Data loading failed, no data to process.")

        processedDependenciesDF = self.validateDataframes(dependencies)

        result = {}

        result["DependencyValidationData"] = processedDependenciesDF

        return result
