from pipeline.base.pipeline_step import PipelineStep
from utils.debug_utility import debug_print
from utils.step_utility import getSimpleID, getSimpleIDList, removeSuffixFromKeys


class DataGraphingStep(PipelineStep):
    debugFlag = "DependencyGrapher"

    def __init__(
        self,
        dataLoaderCLass,
        dataSaverClass,
        originalFileName,
        stepID: str = "DependencyGrapher-0",
        stepInputsIDs: list[str] = ["DependencyExtractorInboundOnly-0"],
        uniqueMethodsScoreMultiplier=3,
    ):
        self.fileName = originalFileName
        self.data_loader = dataLoaderCLass(
            stepIDs=stepInputsIDs, filename=self.fileName
        )
        self.data_saver = dataSaverClass(stepID=stepID, filename=originalFileName)
        self.stepID = getSimpleID(self, stepID)
        self.stepInputsIDs = getSimpleIDList(self, stepInputsIDs)
        self.uniqueMethodsScoreMultiplier = uniqueMethodsScoreMultiplier

    def groupAndGraphData(self, dependencies):

        dependencies = removeSuffixFromKeys(dependencies, "Dependencies")

        dependencyIdentifier = list(dependencies)[0]

        dependenciesDF = dependencies[dependencyIdentifier]
        processedDependenciesDF = (
            dependenciesDF.groupby(
                ["CurrentClassName", f"{dependencyIdentifier}ClassName"]
            )
            .agg(
                totalScore=(f"{dependencyIdentifier}DependencyScore", "sum"),
                uniqueMethodsScore=(f"{dependencyIdentifier}FeatureName", "nunique"),
            )
            .reset_index()
        )

        processedDependenciesDF["uniqueMethodsScore"] = (
            processedDependenciesDF["uniqueMethodsScore"]
            * self.uniqueMethodsScoreMultiplier
        )

        processedDependenciesDF["finalScore"] = (
            processedDependenciesDF["totalScore"]
            + processedDependenciesDF["uniqueMethodsScore"]
        )

        return processedDependenciesDF

    def run(self, data, saveResults=True, loadFromPreviousStep=False):
        dependencies = {}
        expectedDependencyTypes = ["Inbound"]
        if data is not None and loadFromPreviousStep:
            if not expectedDependencyTypes.issubset(data.keys()):
                raise ValueError(
                    f"Data dictionary is missing expected dependency types. Expected: {expectedDependencyTypes}, Found: {list(data.keys())}"
                )
            dependencies = data
        else:
            dependencies = self.data_loader.load()

        if dependencies is None:
            raise ValueError("Data loading failed, no data to process.")

        debug_print(
            self.debugFlag,
            f"Loaded dependencies for graphing: { {k: v.shape for k, v in dependencies.items()} }",
        )

        dependencies = removeSuffixFromKeys(dependencies, "Dependencies")

        processedDependenciesDF = self.groupAndGraphData(dependencies)

        if saveResults:
            debug_print(
                self.debugFlag,
                f"Saving processed graph data with shape: {processedDependenciesDF.shape}",
            )
            self.data_saver.save(processedDependenciesDF)

        result = {}

        result["GraphedData"] = processedDependenciesDF

        debug_print(
            self.debugFlag,
            f"Processed graph data with shape: {processedDependenciesDF.shape}",
        )

        return result
