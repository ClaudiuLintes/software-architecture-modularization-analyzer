from pipeline.base.pipeline_step import PipelineStep
from utils.debug_utility import debug_print
from utils.step_utility import getSimpleID, getSimpleIDList


class GraphSplitterStep(PipelineStep):
    debugFlag = "GraphSplitter"

    def __init__(
        self,
        dataLoaderCLass,
        dataSaverClass,
        originalFileName,
        stepID: str = "GraphSplitter-0",
        stepInputsIDs: list[str] = ["ClassScoringStep-0", "DependencyGrapher-0"],
        minScore=None,
        removedPrecentage=0.1,
    ):
        self.fileName = originalFileName
        self.data_loader = dataLoaderCLass(
            stepIDs=stepInputsIDs, filename=self.fileName
        )
        self.data_saver = dataSaverClass(stepID=stepID, filename=originalFileName)
        self.stepID = getSimpleID(self, stepID)
        self.stepInputsIDs = getSimpleIDList(self, stepInputsIDs)
        self.minScore = minScore
        self.removedPrecentage = removedPrecentage

    def splitDataframesByScore(self, graphedDF, classScoringDF):
        mergedDF = graphedDF.merge(
            classScoringDF[["CurrentClassName", "ClassScore"]],
            on="CurrentClassName",
            how="left",
        )

        threshold = self.minScore

        if threshold is None:
            threshold = mergedDF["ClassScore"].quantile(self.removedPrecentage)

        if threshold is None:
            raise ValueError("Either removedPrecentage or minScore must not be None")

        debug_print(
            self.debugFlag, f"Splitting GraphData with ClassScore less than {threshold}"
        )

        importantClassesDF = mergedDF[mergedDF["ClassScore"] >= threshold].copy()
        unimportantClassesDF = mergedDF[mergedDF["ClassScore"] < threshold].copy()

        importantClassesDF = importantClassesDF.drop(columns=["ClassScore"])
        unimportantClassesDF = unimportantClassesDF.drop(columns=["ClassScore"])

        return importantClassesDF, unimportantClassesDF

    def run(self, data, saveResults=True, loadFromPreviousStep=False):
        dataframes = {}
        if data is not None and loadFromPreviousStep:
            dataframes = data
        else:
            dataframes = self.data_loader.load()

        if dataframes is None:
            raise ValueError("Data loading failed, no data to process.")

        debug_print(
            self.debugFlag,
            f"Loaded dataframes for graph splitting: { {k: v.shape for k, v in dataframes.items()} }",
        )

        importantClassesDF, unimportantClassesDF = self.splitDataframesByScore(
            graphedDF=dataframes["GraphedData"],
            classScoringDF=dataframes["ClassScoringData"],
        )

        result = {}

        result["ApprovedGraphedData"] = importantClassesDF
        result["RejectedGraphedData"] = unimportantClassesDF

        if saveResults:
            debug_print(
                self.debugFlag,
                f"Saving Important Graph Data with shape: {importantClassesDF.shape} and Unimportant Graph Data with shape: {unimportantClassesDF.shape}",
            )
            self.data_saver.save(result)

        debug_print(
            self.debugFlag,
            f"Saving Important Graph Data with shape: {importantClassesDF.shape} and Unimportant Graph Data with shape: {unimportantClassesDF.shape}",
        )

        return result
