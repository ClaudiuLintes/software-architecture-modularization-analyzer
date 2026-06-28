from pipeline.base.pipeline_step import PipelineStep
from utils.debug_utility import debug_print
from utils.debug_utility import PLOT_FLAGS
from utils.config_loader import Config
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

from sknetwork.clustering import Louvain, get_modularity


class LouvainSKNetworkClusteringStep(PipelineStep):
    debugFlag = "SKNetworkLouvainClusterer"

    def __init__(self, seed=1, saveClusterResults=True, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.seed = seed
        self.saveClusterResults = saveClusterResults
        self.clusterAlgorithm = getClusterAlgorithmFromStepID(stepID=self.stepID)
        self.clusterGraphMode = getClusterGraphModeFromStepIDs(
            stepID=self.stepID, stepInputID=self.stepInputsIDs[0]
        )

    def clusterDataWithLouvain(self, approvedGraphDF, rejectedGraphDF):
        adjacencyMatrix, nodes, nodeIndex = dataFrameToSKNetworkMatrix(
            approvedGraphDF,
            "current_class_name",
            "dependency_class_name",
            weightColumn="final_score",
        )

        clusterAlgorithm = Louvain(random_state=self.seed)
        labels = clusterAlgorithm.fit_predict(adjacencyMatrix)

        clusteredDF = labelsToDataFrame(nodes, labels)

        modularityScore = get_modularity(adjacencyMatrix, labels)

        clusterObject = getNetworkxClusterObject(
            graphObject=adjacencyMatrix,
            partitionObject=labels,
            clusterAlgorithm="SKNetwork-Louvain",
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

        if PLOT_FLAGS.get("LouvainSKNetworkClusters", False):
            plotClusterGraph(
                clusterObject=mergedClusterObject,
                title="SKN-Louvain Cluster Visualization",
            )

        return newClusteredDF, modularityScoreDF

    def run(
        self,
        data,
    ):
        approvedGraphDF, rejectedGraphDF = self.step_load_graph_data(data)

        processedDependenciesDF, modularityScoreDF = self.clusterDataWithLouvain(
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
