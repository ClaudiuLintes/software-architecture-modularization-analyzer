from pipeline.base.pipeline_step import PipelineStep
from utils.config_loader import Config
from utils.debug_utility import debug_print
from utils.debug_utility import PLOT_FLAGS
from utils.clustering_utility import (
    plotClusterGraph,
    getNetworkxClusterObject,
    addRejectedDataframeToCluster,
    getClusterAlgorithmFromStepID,
    getClusterGraphModeFromStepIDs,
)
import pandas as pd
import leidenalg
import igraph as ig
import matplotlib.pyplot as plt
import numpy as np


class LeidenIGraphClusteringStep(PipelineStep):
    debugFlag = "IGraphLeidenClusterer"

    def __init__(self, seed=1, saveClusterResults=True, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.seed = seed
        self.saveClusterResults = saveClusterResults
        self.clusterAlgorithm = getClusterAlgorithmFromStepID(stepID=self.stepID)
        self.clusterGraphMode = getClusterGraphModeFromStepIDs(
            stepID=self.stepID, stepInputID=self.stepInputsIDs[0]
        )

    def clusterDataWithLeiden(self, approvedGraphDF, rejectedGraphDF):
        nodes = pd.unique(
            approvedGraphDF[
                ["current_class_name", "dependency_class_name"]
            ].values.ravel()
        )
        nodes_index = {name: idx for idx, name in enumerate(nodes)}

        edges = [
            (
                nodes_index[row["current_class_name"]],
                nodes_index[row["dependency_class_name"]],
            )
            for _, row in approvedGraphDF.iterrows()
        ]

        weights = approvedGraphDF["final_score"].tolist()

        graph = ig.Graph(edges=edges, directed=False)
        graph.vs["name"] = nodes
        graph.es["weight"] = weights

        graph.simplify(combine_edges="sum")
        consolidated_weights = graph.es["weight"]

        partition = leidenalg.find_partition(
            graph,
            leidenalg.ModularityVertexPartition,
            weights=consolidated_weights,
            seed=self.seed,
        )

        clusteredDF = pd.DataFrame(
            {"class_name": graph.vs["name"], "cluster_id": partition.membership}
        )

        modularityScore = graph.modularity(
            partition.membership, weights=consolidated_weights
        )
        debug_print(
            self.debugFlag,
            f"Leiden clustering completed with modularity score: {modularityScore}",
        )

        clusterObject = getNetworkxClusterObject(
            graphObject=graph,
            partitionObject=partition.membership,
            clusterAlgorithm="IGraph-Leiden",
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

        if PLOT_FLAGS.get("LeidenIGraphClusters", False):
            plotClusterGraph(
                clusterObject=mergedClusterObject,
                title="IG-Leiden Cluster Visualization",
            )

        return newClusteredDF, modularityScoreDF

    def run(self, data):
        approvedGraphDF, rejectedGraphDF = self.step_load_graph_data(data)

        processedDependenciesDF, modularityScoreDF = self.clusterDataWithLeiden(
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
