from pipeline.base.pipeline_step import PipelineStep
from utils.debug_utility import debug_print
from utils.run_parameters_utility import RunConfig


class DataGraphingStep(PipelineStep):
    debugFlag = "DependencyGrapher"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.runConfig = RunConfig(run_id=self.runID)
        self.uniqueMethodsScoreMultiplier = (
            self.runConfig.getUniqueMethodsScoreMultiplier()
        )

    def groupAndGraphData(self, dependencies):

        dependenciesDF = dependencies["InboundDependenciesDataframe"]
        processedDependenciesDF = (
            dependenciesDF.groupby(
                [
                    "default_cluster_id",
                    "current_package_name",
                    "current_class_name",
                    "dependency_class_name",
                ]
            )
            .agg(
                total_score=("dependency_score", "sum"),
                unique_methods_score=(f"dependency_feature_name", "nunique"),
            )
            .reset_index()
        )

        processedDependenciesDF["unique_methods_score"] = (
            processedDependenciesDF["unique_methods_score"]
            * self.uniqueMethodsScoreMultiplier
        )

        processedDependenciesDF["final_score"] = (
            processedDependenciesDF["total_score"]
            + processedDependenciesDF["unique_methods_score"]
        )

        return processedDependenciesDF

    def run(self, data):
        expectedDependencyTypes = ["InboundDependenciesDataframe"]
        dependencies = self.step_load_data(
            data=data, expectedDataframes=expectedDependencyTypes
        )

        if dependencies is None:
            raise ValueError("Data loading failed, no data to process.")

        debug_print(
            self.debugFlag,
            f"Loaded dependencies for graphing: { {k: v.shape for k, v in dependencies.items()} }",
        )

        processedDependenciesDF = self.groupAndGraphData(dependencies)

        result = {}

        result["GraphedDataframe"] = processedDependenciesDF

        self.step_save_data(dataframes=result)

        debug_print(
            self.debugFlag,
            f"Processed graph data with shape: {processedDependenciesDF.shape}",
        )

        return result
