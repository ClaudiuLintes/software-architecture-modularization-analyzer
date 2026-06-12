import re

from pipeline.base.pipeline_step import PipelineStep
from utils.debug_utility import debug_print
from utils.step_utility import getSimpleID, getSimpleIDList, removeSuffixFromKeys
from utils.run_parameters_utility import RunConfig
import pandas as pd


class DataCleaningStep(PipelineStep):
    debugFlag = "DataCleaning"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.runConfig = RunConfig(run_id=self.runID)

    def cleanClassName(self, className: str):
        return re.split(r"[\$\[]", className)[0]

    def cleanData(self, dependencies: dict[str, pd.DataFrame]):
        cleaned = {}

        dependenciesKeys = dependencies.keys()

        dependencies = removeSuffixFromKeys(dependencies, "DependenciesDataframe")

        self.dependencyTypeScores = self.runConfig.getDependencyTypeScores()
        self.doScoreDependencyTypes = self.runConfig.getDoScoreDependencyTypes()

        for dependencyType, dependencyDF in dependencies.items():
            if self.doScoreDependencyTypes is True:
                dependencyDF["dependency_score"] = (
                    dependencyDF["dependency_feature_type"]
                    .map(self.dependencyTypeScores)
                    .fillna(1.0)
                )

            dependencyDF = dependencyDF.drop("run_id", axis=1)
            originalColumns = dependencyDF.columns.tolist()

            dependencyDF["CurrentClassBonus"] = dependencyDF[
                "current_class_name"
            ].apply(self.runConfig.getClassNameBonus)
            dependencyDF[f"{dependencyType}ClassBonus"] = dependencyDF[
                "dependency_class_name"
            ].apply(self.runConfig.getClassNameBonus)

            dependencyDF["current_class_name"] = dependencyDF[
                "current_class_name"
            ].apply(self.cleanClassName)
            dependencyDF[f"dependency_class_name"] = dependencyDF[
                f"dependency_class_name"
            ].apply(self.cleanClassName)

            dependencyDF["dependency_score"] = dependencyDF[
                "dependency_score"
            ] * dependencyDF[["CurrentClassBonus", f"{dependencyType}ClassBonus"]].max(
                axis=1
            )

            dependencies[dependencyType] = dependencyDF[originalColumns]

        cleaned = dict(zip(dependenciesKeys, dependencies.values()))

        return cleaned

    def run(self, data):
        dependencies = self.step_load_data(data=data)

        debug_print(
            self.debugFlag,
            f"Loaded dependencies for cleaning: { {k: v.shape for k, v in dependencies.items()} }",
        )

        cleanedDependencies = self.cleanData(dependencies)

        self.step_save_data(dataframes=cleanedDependencies)

        return cleanedDependencies
