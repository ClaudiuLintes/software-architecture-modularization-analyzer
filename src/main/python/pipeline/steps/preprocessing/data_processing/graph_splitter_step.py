from pipeline.base.pipeline_step import PipelineStep
from utils.debug_utility import debug_print
from utils.step_utility import getSimpleID, getSimpleIDList
from utils.run_parameters_utility import RunConfig


class GraphSplitterStep(PipelineStep):
    debugFlag = "GraphSplitter"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.runConfig = RunConfig(run_id=self.runID)
        self.removedPrecentage = self.runConfig.getRemovedValuesThreshold()

    def splitDataframesByScore(self, graphedDF, classScoringDF):
        mergedDF = graphedDF.merge(
            classScoringDF[["current_class_name", "total_class_score"]],
            on="current_class_name",
            how="left",
        )

        threshold = mergedDF["total_class_score"].quantile(self.removedPrecentage)

        if threshold is None:
            raise ValueError("RemovedPrecentage must not be None")

        debug_print(
            self.debugFlag,
            f"Splitting GraphData with total_class_score less than {threshold}",
        )

        importantClassesDF = mergedDF[mergedDF["total_class_score"] >= threshold].copy()
        unimportantClassesDF = mergedDF[
            mergedDF["total_class_score"] < threshold
        ].copy()

        importantClassesDF = importantClassesDF.drop(columns=["total_class_score"])
        unimportantClassesDF = unimportantClassesDF.drop(columns=["total_class_score"])

        importantClassesDF.insert(0, "split_status", "APPROVED")
        unimportantClassesDF.insert(0, "split_status", "REJECTED")

        sources = set(graphedDF["current_class_name"].unique())
        destination = set(graphedDF["dependency_class_name"].unique())

        sourcesImportant = set(importantClassesDF["current_class_name"].unique())
        destinationsImportant = set(
            importantClassesDF["dependency_class_name"].unique()
        )

        allNodes = sources.union(destination)
        allImportantNodes = sourcesImportant.union(destinationsImportant)

        debug_print(
            self.debugFlag,
            f"After split with {self.removedPrecentage} removed Precentage, {len(allNodes)} Nodes split into {len(allImportantNodes)} important nodes and {len(allNodes)-len(allImportantNodes)} unimportant classes were found.",
        )

        return importantClassesDF, unimportantClassesDF

    def run(self, data):
        dataframes = self.step_load_data(data=data)

        debug_print(
            self.debugFlag,
            f"Loaded dataframes for graph splitting: { {k: v.shape for k, v in dataframes.items()} }",
        )

        importantClassesDF, unimportantClassesDF = self.splitDataframesByScore(
            graphedDF=dataframes["GraphedDataframe"],
            classScoringDF=dataframes["ClassScoringDataframe"],
        )

        result = {}

        result["ApprovedGraphedDataframe"] = importantClassesDF
        result["RejectedGraphedDataframe"] = unimportantClassesDF

        self.step_save_data(dataframes=result)

        debug_print(
            self.debugFlag,
            f"Saving Important Graph Data with shape: {importantClassesDF.shape} and Unimportant Graph Data with shape: {unimportantClassesDF.shape}",
        )

        return result
