from pipeline.base.pipeline_step import PipelineStep
from utils.config_loader import Config
from utils.step_utility import getSimpleID, getSimpleIDList
from utils.debug_utility import debug_print
from utils.debug_utility import PLOT_FLAGS
from utils.clustering_utility import (
    dataFrameToSKNetworkMatrix,
    labelsToDataFrame,
    plotClusterGraph,
    getNetworkxClusterObject,
)
import pandas as pd
import matplotlib.pyplot as plt

from IPython.display import SVG
import numpy as np

from sknetwork.clustering import Leiden, get_modularity
from sknetwork.linalg import normalize
from sknetwork.utils import get_membership
from sknetwork.visualization import visualize_graph, visualize_bigraph


class LeidenSKNetworkClusteringStep(PipelineStep):
    debugFlag = "LeidenClusterer"

    def __init__(
        self,
        dataLoaderCLass,
        dataSaverClass,
        originalFileName,
        stepID: str = "LeidenClusterer-0",
        stepInputsIDs: list[str] = ["DependencyGrapher-0"],
        seed=None,
    ):
        self.fileName = originalFileName
        self.data_loader = dataLoaderCLass(
            stepIDs=stepInputsIDs, filename=self.fileName
        )
        self.data_saver = dataSaverClass(stepID=stepID, filename=originalFileName)
        self.stepID = getSimpleID(stepID)
        self.stepInputsIDs = getSimpleIDList(stepInputsIDs)
        self.seed = seed

    def clusterDataWithLeiden(self, graphDataDF):
        adjacencyMatrix, nodes, node_index = dataFrameToSKNetworkMatrix(
            graphDataDF,
            "CurrentClassName",
            "InboundClassName",
            weightColumn="finalScore",
        )

        clusterAlgorithm = Leiden(
            random_state=self.seed
        )  # From tests the seed setting seems to not work !
        labels = clusterAlgorithm.fit_predict(adjacencyMatrix)

        clusteredDF = labelsToDataFrame(nodes, labels)

        modularityScore = get_modularity(adjacencyMatrix, labels)

        clusterObject = getNetworkxClusterObject(
            graphObject=adjacencyMatrix,
            partitionObject=labels,
            modularity=modularityScore,
        )

        modularityScoreDF = clusterObject.modularityScoreDF

        if PLOT_FLAGS.get("LeidenSKNetworkClusters", False):
            plotClusterGraph(
                clusterObject=clusterObject,
                title="SKN-Leiden Cluster Visualization",
            )

        return clusteredDF, modularityScoreDF

    def run(self, data, saveResults=True, loadFromPreviousStep=False):
        config = Config()
        expectedDataTypes = ["GraphedData", "TrimmedGraphedData"]
        if data is not None and loadFromPreviousStep:
            if not expectedDataTypes.issubset(data.keys()):
                raise ValueError(
                    f"Data dictionary is missing expected data types. Expected: {expectedDataTypes}, Found: {list(data.keys())}"
                )
            dependencies = data
        else:
            dependencies = self.data_loader.load()

        if dependencies is None:
            raise ValueError("Data loading failed, no data to process.")

        fileSubnameKeys = list(config.get_file_subnames(self.stepInputsIDs[0]).keys())

        dependenciesDF = dependencies[fileSubnameKeys[0]]

        debug_print(
            self.debugFlag,
            f"Loaded graph data for clustering with shape: {dependenciesDF.shape}",
        )

        processedDependenciesDF, modularityScoreDF = self.clusterDataWithLeiden(
            dependenciesDF
        )

        result = {}

        result["LeidenClusteredData"] = processedDependenciesDF
        result["ModularityScore"] = modularityScoreDF

        if saveResults:
            debug_print(
                self.debugFlag,
                f"Saving clustered data with shape: {processedDependenciesDF.shape} and modularity score: {modularityScoreDF['ModularityScore'].iloc[0]:.4f}",
            )
            self.data_saver.save(result)

        debug_print(
            self.debugFlag,
            f"Processed clustered data with shape: {processedDependenciesDF.shape}",
        )

        return result
