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
    loadGraphData,
    addRejectedDataframeToCluster,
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
    debugFlag = "SKNetworkLeidenClusterer"

    def __init__(
        self,
        dataLoaderCLass,
        dataSaverClass,
        originalFileName,
        stepID: str = "SKNetworkLeidenClusterer-0",
        stepInputsIDs: list[str] = ["DependencyGrapher-0"],
        seed=1,
    ):
        self.fileName = originalFileName
        self.data_loader = dataLoaderCLass(
            stepIDs=stepInputsIDs, filename=self.fileName
        )
        self.data_saver = dataSaverClass(stepID=stepID, filename=originalFileName)
        self.stepID = getSimpleID(stepID)
        self.fullStepID = stepID
        self.stepInputsIDs = getSimpleIDList(stepInputsIDs)
        self.seed = seed

    def clusterDataWithLeiden(self, approvedGraphDF, rejectedGraphDF):
        adjacencyMatrix, nodes, node_index = dataFrameToSKNetworkMatrix(
            approvedGraphDF,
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
            clusterSeed=self.seed,
            stepID=self.fullStepID,
            modularity=modularityScore,
            nodeNames=nodes,
        )

        mergedClusterObject, newClusteredDF = addRejectedDataframeToCluster(
            clusterObject=clusterObject,
            clusteredDF=clusteredDF,
            rejectedGraphDF=rejectedGraphDF,
        )

        modularityScoreDF = mergedClusterObject.modularityScoreDF

        if PLOT_FLAGS.get("LeidenSKNetworkClusters", False):
            plotClusterGraph(
                clusterObject=mergedClusterObject,
                title="SKN-Leiden Cluster Visualization",
            )

        return newClusteredDF, modularityScoreDF

    def run(self, data, saveResults=True, loadFromPreviousStep=False):

        approvedGraphDF, rejectedGraphDF = loadGraphData(
            data_loader=self.data_loader,
            stepGraphInputIds=self.stepInputsIDs[0],
            data=data,
            loadFromPreviousStep=loadFromPreviousStep,
        )

        processedDependenciesDF, modularityScoreDF = self.clusterDataWithLeiden(
            approvedGraphDF=approvedGraphDF, rejectedGraphDF=rejectedGraphDF
        )

        result = {}
        resultAppend = {}

        result["ClusteredData"] = processedDependenciesDF
        resultAppend["ModularityScore"] = modularityScoreDF

        if saveResults:
            debug_print(
                self.debugFlag,
                f"Saving clustered data with shape: {processedDependenciesDF.shape} and modularity score: {modularityScoreDF['ModularityScore'].iloc[0]:.4f}",
            )
            self.data_saver.save(data=result)
            self.data_saver.save(data=resultAppend, append=True)
        debug_print(
            self.debugFlag,
            f"Processed clustered data with shape: {processedDependenciesDF.shape}",
        )

        return result | resultAppend
