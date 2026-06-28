from pipeline.base.pipeline_step import PipelineStep
from utils.config_loader import Config
from utils.debug_utility import debug_print
from utils.debug_utility import PLOT_FLAGS
from utils.clustering_utility import (
    dataFrameToSKNetworkMatrix,
    labelsToDataFrame,
    plotClusterGraph,
    getNetworkxClusterObject,
    addRejectedDataframeToCluster,
    getClusterAlgorithmFromStepID,
    getClusterGraphModeFromStepIDs,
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

    def __init__(self, seed=1, saveClusterResults=True, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.seed = seed
        self.saveClusterResults = saveClusterResults
        self.clusterAlgorithm = getClusterAlgorithmFromStepID(stepID=self.stepID)
        self.clusterGraphMode = getClusterGraphModeFromStepIDs(
            stepID=self.stepID, stepInputID=self.stepInputsIDs[0]
        )

    def clusterDataWithLeiden(self, approvedGraphDF, rejectedGraphDF):
        adjacencyMatrix, nodes, node_index = dataFrameToSKNetworkMatrix(
            approvedGraphDF,
            "current_class_name",
            "dependency_class_name",
            weightColumn="final_score",
        )

        clusterAlgorithm = Leiden(
            random_state=self.seed
        )  # From tests the seed setting seems to not work (modularity not consistent) !
        labels = clusterAlgorithm.fit_predict(adjacencyMatrix)

        clusteredDF = labelsToDataFrame(nodes, labels)

        modularityScore = get_modularity(adjacencyMatrix, labels)

        clusterObject = getNetworkxClusterObject(
            graphObject=adjacencyMatrix,
            partitionObject=labels,
            clusterAlgorithm="SKNetwork-Leiden",
            modularity=modularityScore,
            nodeNames=nodes,
        )

        mergedClusterObject, newClusteredDF = addRejectedDataframeToCluster(
            clusterObject=clusterObject,
            clusteredDF=clusteredDF,
            approvedGraphDF=approvedGraphDF,
            rejectedGraphDF=rejectedGraphDF,
        )

        modularityScoreDF = mergedClusterObject.modularityScoreDF

        if PLOT_FLAGS.get("LeidenSKNetworkClusters", False):
            plotClusterGraph(
                clusterObject=mergedClusterObject,
                title="SKN-Leiden Cluster Visualization",
            )

        return newClusteredDF, modularityScoreDF

    def run(
        self,
        data,
    ):

        approvedGraphDF, rejectedGraphDF = self.step_load_graph_data(data)

        processedDependenciesDF, modularityScoreDF = self.clusterDataWithLeiden(
            approvedGraphDF=approvedGraphDF, rejectedGraphDF=rejectedGraphDF
        )

        result = {}
        resultAppend = {}

        processedDependenciesDF.rename(
            columns={"ClassName": "class_name", "ClusterID": "cluster_id"}, inplace=True
        )

        result["ClusteredDataframe"] = processedDependenciesDF
        resultAppend["ModularityScore"] = modularityScoreDF

        if self.saveClusterResults:
            self.step_save_data(result, seed=self.seed)
        self.step_save_data(resultAppend, seed=self.seed, append=True)

        return result | resultAppend
