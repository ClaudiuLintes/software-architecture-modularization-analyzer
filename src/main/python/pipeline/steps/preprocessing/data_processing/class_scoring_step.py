from pipeline.base.pipeline_step import PipelineStep
from utils.debug_utility import debug_print
from utils.step_utility import removeSuffixFromKeys
from utils.run_parameters_utility import RunConfig
import pandas as pd


class ClassScoringStep(PipelineStep):
    debugFlag = "ClassScoringStep"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.runConfig = RunConfig(run_id=self.runID)
        self.uniqueMethodsScoreMultiplier = (
            self.runConfig.getUniqueMethodsScoreMultiplier()
        )
        self.uniqueClassesScoreMultiplier = (
            self.runConfig.getUniqueClassesScoreMultiplier()
        )
        self.dependencyScoreWeights = self.runConfig.getDependencyScoreWeights()
        self.dependencyTypeScores = self.runConfig.getDependencyTypeScores()
        self.doScoreDependencyTypes = self.runConfig.getDoScoreDependencyTypes()

    def groupAndGetAddImportance(self, dependencies: dict[str, pd.DataFrame]):
        processed = {}

        dependencies = removeSuffixFromKeys(dependencies, "DependenciesDataframe")

        # Process each dependency type separately and store the results the processed dictionary
        for dependencyType, dependencyDF in dependencies.items():

            if self.doScoreDependencyTypes is True:
                dependencyDF["dependency_score"] = (
                    dependencyDF["dependency_type"]
                    .map(self.dependencyTypeScores)
                    .fillna(0.0)
                )

            processedDependenciesDF = (
                dependencyDF.groupby("current_class_name")
                .agg(
                    total_class_score=("dependency_score", "sum"),
                    unique_methods_score=(f"dependency_feature_name", "nunique"),
                    unique_classes_score=(f"dependency_class_name", "nunique"),
                )
                .reset_index()
            )

            processedDependenciesDF["unique_methods_score"] = (
                processedDependenciesDF["unique_methods_score"]
                * self.uniqueMethodsScoreMultiplier
            )

            processedDependenciesDF["unique_classes_score"] = (
                processedDependenciesDF["unique_classes_score"]
                * self.uniqueClassesScoreMultiplier
            )

            processedDependenciesDF["final_score"] = (
                processedDependenciesDF["total_class_score"]
                + processedDependenciesDF["unique_methods_score"]
                + processedDependenciesDF["unique_classes_score"]
            )

            processed[dependencyType] = processedDependenciesDF[
                ["current_class_name", "final_score"]
            ].rename(columns={"final_score": dependencyType})

        # Merge the processed DataFrames for each dependency type on 'current_class_name'
        merged = None
        for dependencyType, processedDF in processed.items():
            if merged is None:
                merged = processedDF
            else:
                merged = pd.merge(
                    merged, processedDF, on="current_class_name", how="outer"
                )

        # Fill NaN values with 0 for classes that may not have certain dependency types
        merged = merged.fillna(0)

        merged["total_class_score"] = 0

        for dependencyType in dependencies.keys():
            merged["total_class_score"] = (
                merged["total_class_score"]
                + merged[dependencyType] * self.dependencyScoreWeights[dependencyType]
            )

        scoreRenameMap = {
            "Inbound": "importance_score",
            "Outbound": "complexity_score",
            "Self": "selfcomplexity_score",
        }

        merged = merged.rename(columns=scoreRenameMap)

        return merged

    def run(self, data):
        dependencies = self.step_load_data(data=data)

        debug_print(
            self.debugFlag,
            f"Loaded dependencies for scoring: { {k: v.shape for k, v in dependencies.items()} }",
        )

        processedDependenciesDF = self.groupAndGetAddImportance(dependencies)

        result = {}

        result["ClassScoringDataframe"] = processedDependenciesDF

        self.step_save_data(dataframes=result)

        debug_print(
            self.debugFlag,
            f"Processed class scores with shape: {processedDependenciesDF.shape}",
        )

        return result
