from utils.debug_utility import debug_print
from utils.step_utility import getSimpleID
from utils.config_loader import Config
from pipeline.base.pipeline_step import PipelineStep
import time
from tqdm import tqdm


class PipelineController:
    debugFlag = "PipelineController"

    def __init__(self):
        self.steps = []
        self.clusteringSteps = []
        self.pipelineData = {}
        self.config = Config()

    def add_step(self, step):
        self.steps.append(step)

    def add_steps(self, steps):
        self.steps.extend(steps)

    def add_clustering_step(self, step):
        self.clusteringSteps.append(step)

    def add_clustering_steps(self, step):
        self.clusteringSteps.extend(step)

    def run_pipeline(self, data: dict | None = None) -> dict:

        for idx, step in enumerate(tqdm(self.steps, desc="Running Pipeline Steps")):

            if not isinstance(step, PipelineStep):
                raise TypeError(
                    f"Provided step is not an instance of PipelineStep. Got {type(step)} instead."
                )

            debug_print(
                self.debugFlag, f"Running step {idx+1}: {step.__class__.__name__}"
            )

            data = step.run(self.pipelineData)

            if not isinstance(data, dict):
                raise TypeError(
                    f"Step {step.__class__.__name__} did not return a dictionary. Got {type(data)} instead."
                )

            debug_print(self.debugFlag, f"Completed step: {step.__class__.__name__}")
            debug_print(
                self.debugFlag,
                f"Data keys after step {step.__class__.__name__}: {list(data.keys())}",
            )
            self.pipelineData.update(data)
        debug_print(self.debugFlag, "Pipeline execution completed.")
        return data

    def run_clustering(self, data: dict | None = None) -> dict:
        clusterInputStepIDs = ["DependencyGrapher", "GraphSplitter"]
        clusterInputs = {}
        for stepID in clusterInputStepIDs:
            dataframeIDs = []
            for dataframeID in self.config.get_step_dataframe_list(stepID=stepID):
                if dataframeID not in self.pipelineData:
                    raise ValueError(
                        f"PipelineData doesn't have the clustering input data necessary! [ Missing: {dataframeID}]"
                    )
                dataframeIDs.append(dataframeID)

            clusterInputs[stepID] = dataframeIDs

        graphData = {
            k: v
            for k, v in self.pipelineData.items()
            if k in clusterInputs["DependencyGrapher"]
        }
        splitGraphData = {
            k: v
            for k, v in self.pipelineData.items()
            if k in clusterInputs["GraphSplitter"]
        }

        data = {}
        data["DependencyGrapher"] = graphData
        data["GraphSplitter"] = splitGraphData

        for idx, step in enumerate(
            tqdm(self.clusteringSteps, desc="Running clustering steps")
        ):
            if not isinstance(step, PipelineStep):
                raise TypeError(
                    f"Provided step is not an instance of PipelineStep. Got {type(step)} instead."
                )

            debug_print(
                self.debugFlag,
                f"Running Clustering step {idx+1}: {step.__class__.__name__}",
            )
            step.run(data[getSimpleID(step.stepInputsIDs[0])])

            debug_print(self.debugFlag, f"Completed step: {step.__class__.__name__}")

            debug_print(self.debugFlag, "Clustering execution completed.")

    def run_single_step(
        self,
        step,
        data: dict | None = None,
    ) -> dict:

        if not isinstance(step, PipelineStep):
            raise TypeError(
                f"Provided step is not an instance of PipelineStep. Got {type(step)} instead."
            )

        debug_print(self.debugFlag, f"Running single step: {step.__class__.__name__}")

        result = step.run(data=data)

        if not isinstance(result, dict):
            raise TypeError(
                f"Step {step.__class__.__name__} did not return a dictionary. Got {type(result)} instead."
            )

        debug_print(self.debugFlag, f"Completed single step: {step.__class__.__name__}")
        debug_print(
            self.debugFlag,
            f"Data keys after single step {step.__class__.__name__}: {list(result.keys())}",
        )

        return result
