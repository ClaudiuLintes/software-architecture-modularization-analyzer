from pipeline.base.pipeline_step import PipelineStep
from utils.debug_utility import debug_print
from utils.debug_utility import PLOT_FLAGS
from utils.config_loader import Config
from utils.clustering_utility import (
    plotClusterGraph,
    getNetworkxClusterObject,
    addRejectedDataframeToCluster,
    getClusterAlgorithmFromStepID,
    getClusterGraphModeFromStepIDs,
)
import pandas as pd
import networkx as nx
import community as community_louvain
import matplotlib.pyplot as plt


class ManualNetworkxClusteringStep(PipelineStep):
    debugFlag = "ManualNetworkXClusterer"

    def __init__(self, saveClusterResults=True, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.saveClusterResults = saveClusterResults
        self.clusterAlgorithm = getClusterAlgorithmFromStepID(stepID=self.stepID)
        self.clusterGraphMode = getClusterGraphModeFromStepIDs(
            stepID=self.stepID, stepInputID=self.stepInputsIDs[0]
        )

    def getManuaPartition(self, dataframe: pd.DataFrame, graph: nx.Graph):
        partition = {}
        for _, row in dataframe.iterrows():
            source = row["current_class_name"]
            destination = row["dependency_class_name"]
            cluster_id = row["default_cluster_id"]

            if graph.has_node(source):
                partition[source] = cluster_id
            if graph.has_node(destination):
                partition[destination] = cluster_id
        return partition

    def clusterDataManually(self, approvedGraphDF, rejectedGraphDF):
        partition = {}
        graph = nx.Graph()
        for _, row in approvedGraphDF.iterrows():
            source = row["current_class_name"]
            destination = row["dependency_class_name"]
            weight = row["final_score"]
            graph.add_edge(source, destination, weight=weight)

        partition = self.getManuaPartition(approvedGraphDF, graph)

        clusteredDF = pd.DataFrame(
            list(partition.items()), columns=["class_name", "cluster_id"]
        )

        modularityScore = community_louvain.modularity(
            partition, graph, weight="weight"
        )

        debug_print(
            self.debugFlag,
            f"Manual clustering completed with modularity score: {modularityScore}",
        )

        clusterObject = getNetworkxClusterObject(
            graphObject=graph,
            partitionObject=partition,
            clusterAlgorithm="Default-Cluster",
            modularity=modularityScore,
        )

        mergedClusterObject, newClusteredDF = addRejectedDataframeToCluster(
            clusterObject=clusterObject,
            clusteredDF=clusteredDF,
            approvedGraphDF=approvedGraphDF,
            rejectedGraphDF=rejectedGraphDF,
        )

        modularityScoreDF = mergedClusterObject.modularityScoreDF

        if PLOT_FLAGS.get("ManualNetworkxClusters", False):
            plotClusterGraph(
                clusterObject=mergedClusterObject,
                title="NX-Louvain Cluster Visualization",
            )

        return newClusteredDF, modularityScoreDF

    def run(self, data):
        approvedGraphDF, rejectedGraphDF = self.step_load_graph_data(data)

        processedDependenciesDF, modularityScoreDF = self.clusterDataManually(
            approvedGraphDF=approvedGraphDF, rejectedGraphDF=rejectedGraphDF
        )

        result = {}
        resultAppend = {}

        result["ClusteredDataframe"] = processedDependenciesDF
        resultAppend["ModularityScore"] = modularityScoreDF

        if self.saveClusterResults:
            self.step_save_data(result)
        self.step_save_data(resultAppend, append=True)

        return result | resultAppend
