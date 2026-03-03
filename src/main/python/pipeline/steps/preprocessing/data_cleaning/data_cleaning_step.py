from pipeline.base.pipeline_step import PipelineStep
from utils.debug_utility import debug_print
from utils.step_utility import (
    getSimpleID,
    getSimpleIDList,
    removeSuffixFromKeys,
    getClassNameBonus,
    cleanClassName,
)
import pandas as pd


class DataCleaningStep(PipelineStep):
    debugFlag = "DataCleaning"

    def __init__(
        self,
        dataLoaderCLass,
        dataSaverClass,
        originalFileName,
        stepID: str = "DataCleaningStep-0",
        stepInputsIDs: list[str] = ["DependencyExtractor-0"],
    ):
        self.fileName = originalFileName
        self.data_loader = dataLoaderCLass(
            stepIDs=stepInputsIDs, filename=self.fileName
        )
        self.data_saver = dataSaverClass(stepID=stepID, filename=originalFileName)
        self.stepID = getSimpleID(self, stepID)
        self.stepInputsIDs = getSimpleIDList(self, stepInputsIDs)

    def cleanData(self, dependencies: dict[str, pd.DataFrame]):
        cleaned = {}

        dependenciesKeys = dependencies.keys()

        dependencies = removeSuffixFromKeys(dependencies, "Dependencies")

        for dependencyType, dependencyDF in dependencies.items():
            originalColumns = dependencyDF.columns.tolist()

            dependencyDF["CurrentClassBonus"] = dependencyDF["CurrentClassName"].apply(
                getClassNameBonus
            )
            dependencyDF[f"{dependencyType}ClassBonus"] = dependencyDF[
                f"{dependencyType}ClassName"
            ].apply(getClassNameBonus)

            dependencyDF["CurrentClassName"] = dependencyDF["CurrentClassName"].apply(
                cleanClassName
            )
            dependencyDF[f"{dependencyType}ClassName"] = dependencyDF[
                f"{dependencyType}ClassName"
            ].apply(cleanClassName)

            dependencyDF[f"{dependencyType}DependencyScore"] = dependencyDF[
                f"{dependencyType}DependencyScore"
            ] * dependencyDF[["CurrentClassBonus", f"{dependencyType}ClassBonus"]].max(
                axis=1
            )

            dependencies[dependencyType] = dependencyDF[originalColumns]

        cleaned = dict(zip(dependenciesKeys, dependencies.values()))

        return cleaned

    def run(self, data, saveResults=True, loadFromPreviousStep=False):
        dependencies = {}
        if data is not None and loadFromPreviousStep:
            dependencies = data
        else:
            dependencies = self.data_loader.load()

        if dependencies is None:
            raise ValueError("Data loading failed, no data to process.")

        debug_print(
            self.debugFlag,
            f"Loaded dependencies for cleaning: { {k: v.shape for k, v in dependencies.items()} }",
        )

        cleanedDependencies = self.cleanData(dependencies)

        if saveResults:
            debug_print(self.debugFlag, f"Saving cleaned data: {cleanedDependencies}")
            self.data_saver.save(cleanedDependencies)

        return cleanedDependencies
