import time
import argparse
import pandas as pd
import sys
from tqdm import tqdm

from utils.debug_utility import debug_print
from utils.step_utility import getSimpleID
from utils.config_loader import Config
from pipeline.base.pipeline_step import PipelineStep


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

    def run_pipeline(self, data: dict | None = None):

        for idx, step in enumerate(
            tqdm(self.steps, file=sys.stdout, desc="Running Pipeline Steps")
        ):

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

    def run_clustering(self, args: argparse.Namespace, data: dict | None = None):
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

        integrityDataRows = []

        for idx, step in enumerate(
            tqdm(self.clusteringSteps, file=sys.stdout, desc="Running clustering steps")
        ):
            if not isinstance(step, PipelineStep):
                raise TypeError(
                    f"Provided step is not an instance of PipelineStep. Got {type(step)} instead."
                )

            debug_print(
                self.debugFlag,
                f"Running Clustering step {idx+1}: {step.__class__.__name__}",
            )
            clusterData = step.run(data[getSimpleID(step.stepInputsIDs[0])])

            if args.integrity_checker_mode:
                integrityDataRows.append(
                    {
                        "cluster_algorithm": step.clusterAlgorithm,
                        "cluster_graph_mode": step.clusterGraphMode,
                        "number_of_nodes": len(clusterData["ClusteredDataframe"]),
                    }
                )

            debug_print(self.debugFlag, f"Completed step: {step.__class__.__name__}")

            debug_print(self.debugFlag, "Clustering execution completed.")

        if args.integrity_checker_mode:
            integrityDataframe = pd.DataFrame(integrityDataRows)
            baseNumberOfNodes = int(
                integrityDataframe.loc[
                    integrityDataframe["cluster_algorithm"] == "Default-Cluster",
                    "number_of_nodes",
                ].item()
            )
            print(f"[I] Running Integrity Checker")
            print(
                f"[I] Base Network Extraction: {baseNumberOfNodes} Unique Classes Identified"
            )
            print(f"[I] Running Check on available Community Detection Algorithm...")
            passedIdx = 0
            nodeLoss = 0
            for idx, row in integrityDataframe.iterrows():
                algorithmStatus = f"   -> {row.cluster_algorithm} [{row.cluster_graph_mode}] Complete."
                resultStatus = "FAILED"
                if row.number_of_nodes == baseNumberOfNodes:
                    resultStatus = "PASSED"
                    passedIdx = passedIdx + 1
                nodeLoss = baseNumberOfNodes - row.number_of_nodes
                print(
                    f"{algorithmStatus:<50} [Found Nodes: {row.number_of_nodes} / {baseNumberOfNodes}] -> {resultStatus}"
                )
            if passedIdx == idx + 1:
                print(
                    f"[SUCCESS] Node Clustering Invariance verified. Pipeline data loss = {nodeLoss}"
                )
            else:
                print(
                    f"[FAIL] Node Clustering Invariance has failed. Pipeline data loss = {nodeLoss}"
                )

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
