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


class LouvainNetworkxClusteringStep(PipelineStep):
    debugFlag = "NetworkXLouvainClusterer"

    def __init__(self, seed=1, saveClusterResults=True, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.seed = seed
        self.saveClusterResults = saveClusterResults
        self.clusterAlgorithm = getClusterAlgorithmFromStepID(stepID=self.stepID)
        self.clusterGraphMode = getClusterGraphModeFromStepIDs(
            stepID=self.stepID, stepInputID=self.stepInputsIDs[0]
        )

    def clusterDataWithLouvain(self, approvedGraphDF, rejectedGraphDF):
        graph = nx.Graph()
        for _, row in approvedGraphDF.iterrows():
            source = row["current_class_name"]
            destination = row["dependency_class_name"]
            weight = row["final_score"]
            graph.add_edge(source, destination, weight=weight)

        partition = community_louvain.best_partition(
            graph, weight="weight", resolution=1.0, random_state=self.seed
        )

        clusteredDF = pd.DataFrame(
            list(partition.items()), columns=["class_name", "cluster_id"]
        )

        modularityScore = community_louvain.modularity(
            partition, graph, weight="weight"
        )

        debug_print(
            self.debugFlag,
            f"Louvain clustering completed with modularity score: {modularityScore}",
        )

        clusterObject = getNetworkxClusterObject(
            graphObject=graph,
            partitionObject=partition,
            clusterAlgorithm="NetworkX-Louvain",
            modularity=modularityScore,
        )

        mergedClusterObject, newClusteredDF = addRejectedDataframeToCluster(
            clusterObject=clusterObject,
            clusteredDF=clusteredDF,
            approvedGraphDF=approvedGraphDF,
            rejectedGraphDF=rejectedGraphDF,
        )

        modularityScoreDF = mergedClusterObject.modularityScoreDF

        if PLOT_FLAGS.get("LouvainNetworkxClusters", False):
            plotClusterGraph(
                clusterObject=mergedClusterObject,
                title="NX-Louvain Cluster Visualization",
            )

        return newClusteredDF, modularityScoreDF

    def run(self, data):
        approvedGraphDF, rejectedGraphDF = self.step_load_graph_data(data)

        processedDependenciesDF, modularityScoreDF = self.clusterDataWithLouvain(
            approvedGraphDF=approvedGraphDF, rejectedGraphDF=rejectedGraphDF
        )

        result = {}
        resultAppend = {}

        result["ClusteredDataframe"] = processedDependenciesDF
        resultAppend["ModularityScore"] = modularityScoreDF

        if self.saveClusterResults:
            self.step_save_data(result, seed=self.seed)
        self.step_save_data(resultAppend, seed=self.seed, append=True)

        return result | resultAppend
