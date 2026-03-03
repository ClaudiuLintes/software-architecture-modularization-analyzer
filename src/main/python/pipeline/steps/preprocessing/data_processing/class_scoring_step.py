from pipeline.base.pipeline_step import PipelineStep
from utils.debug_utility import debug_print
from utils.step_utility import getSimpleID, getSimpleIDList, removeSuffixFromKeys
import pandas as pd


class ClassScoringStep(PipelineStep):
    debugFlag = "ClassScoringStep"

    def __init__(
        self,
        dataLoaderCLass,
        dataSaverClass,
        originalFileName,
        stepID: str = "ClassScoringStep-0",
        stepInputsIDs: list[str] = ["DependencyExtractor-0"],
        uniqueMethodsScoreMultiplier=3,
        uniqueClassesScoreMultiplier=5,
        dependencyScoreWeights={"Inbound": 1.0, "Outbound": 0.25, "Self": 0.25},
    ):
        self.fileName = originalFileName
        self.data_loader = dataLoaderCLass(
            stepIDs=stepInputsIDs, filename=self.fileName
        )
        self.data_saver = dataSaverClass(stepID=stepID, filename=originalFileName)
        self.stepID = getSimpleID(self, stepID)
        self.stepInputsIDs = getSimpleIDList(self, stepInputsIDs)
        self.uniqueMethodsScoreMultiplier = uniqueMethodsScoreMultiplier
        self.uniqueClassesScoreMultiplier = uniqueClassesScoreMultiplier
        self.dependencyScoreWeights = dependencyScoreWeights

    def groupAndGetAddImportance(self, dependencies: dict[str, pd.DataFrame]):
        processed = {}

        dependencies = removeSuffixFromKeys(dependencies, "Dependencies")

        # Process each dependency type separately and store the results the processed dictionary
        for dependencyType, dependencyDF in dependencies.items():
            processedDependenciesDF = (
                dependencyDF.groupby("CurrentClassName")
                .agg(
                    totalScore=(f"{dependencyType}DependencyScore", "sum"),
                    uniqueMethodsScore=(f"{dependencyType}FeatureName", "nunique"),
                    uniqueClassesScore=(f"{dependencyType}ClassName", "nunique"),
                )
                .reset_index()
            )

            processedDependenciesDF["uniqueMethodsScore"] = (
                processedDependenciesDF["uniqueMethodsScore"]
                * self.uniqueMethodsScoreMultiplier
            )

            processedDependenciesDF["uniqueClassesScore"] = (
                processedDependenciesDF["uniqueClassesScore"]
                * self.uniqueClassesScoreMultiplier
            )

            processedDependenciesDF["finalScore"] = (
                processedDependenciesDF["totalScore"]
                + processedDependenciesDF["uniqueMethodsScore"]
                + processedDependenciesDF["uniqueClassesScore"]
            )

            processed[dependencyType] = processedDependenciesDF[
                ["CurrentClassName", "finalScore"]
            ].rename(columns={"finalScore": dependencyType})

        # Merge the processed DataFrames for each dependency type on 'CurrentClassName'
        merged = None
        for dependencyType, processedDF in processed.items():
            if merged is None:
                merged = processedDF
            else:
                merged = pd.merge(
                    merged, processedDF, on="CurrentClassName", how="outer"
                )

        # Fill NaN values with 0 for classes that may not have certain dependency types
        merged = merged.fillna(0)

        merged["ClassScore"] = 0

        for dependencyType in dependencies.keys():
            merged["ClassScore"] = (
                merged["ClassScore"]
                + merged[dependencyType] * self.dependencyScoreWeights[dependencyType]
            )

        scoreRenameMap = {
            "Inbound": "ImportanceScore(Inbound)",
            "Outbound": "ComplexityScore(Outbound)",
            "Self": "SelfComplexityScore(Self)",
        }

        merged = merged.rename(columns=scoreRenameMap)

        return merged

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
            f"Loaded dependencies for scoring: { {k: v.shape for k, v in dependencies.items()} }",
        )

        processedDependenciesDF = self.groupAndGetAddImportance(dependencies)

        if saveResults:
            debug_print(
                self.debugFlag,
                f"Saving processed class scores with shape: {processedDependenciesDF.shape}",
            )
            self.data_saver.save(processedDependenciesDF)

        result = {}

        result["ClassScoringData"] = processedDependenciesDF

        debug_print(
            self.debugFlag,
            f"Processed class scores with shape: {processedDependenciesDF.shape}",
        )

        return result
