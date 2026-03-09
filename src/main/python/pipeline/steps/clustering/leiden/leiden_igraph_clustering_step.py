from pipeline.base.pipeline_step import PipelineStep
from utils.config_loader import Config
from utils.step_utility import getSimpleID, getSimpleIDList
from utils.debug_utility import debug_print
from utils.debug_utility import PLOT_FLAGS
from utils.clustering_utility import (
    plotClusterGraph,
    getNetworkxClusterObject,
    loadGraphData,
    addRejectedDataframeToCluster,
)
import pandas as pd
import leidenalg
import igraph as ig
import matplotlib.pyplot as plt
import numpy as np


class LeidenIGraphClusteringStep(PipelineStep):
    debugFlag = "IGraphLeidenClusterer"

    def __init__(
        self,
        dataLoaderCLass,
        dataSaverClass,
        originalFileName,
        stepID: str = "IGraphLeidenClusterer-0",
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
        nodes = pd.unique(
            approvedGraphDF[["CurrentClassName", "InboundClassName"]].values.ravel()
        )
        nodes_index = {name: idx for idx, name in enumerate(nodes)}

        edges = [
            (nodes_index[row["CurrentClassName"]], nodes_index[row["InboundClassName"]])
            for _, row in approvedGraphDF.iterrows()
        ]

        weights = approvedGraphDF["finalScore"].tolist()

        graph = ig.Graph(edges=edges, directed=False)
        graph.vs["name"] = nodes
        graph.es["weight"] = weights

        partition = leidenalg.find_partition(
            graph, leidenalg.ModularityVertexPartition, weights=weights, seed=self.seed
        )

        clusteredDF = pd.DataFrame(
            {"ClassName": graph.vs["name"], "ClusterID": partition.membership}
        )

        modularityScore = partition.modularity
        debug_print(
            self.debugFlag,
            f"Leiden clustering completed with modularity score: {modularityScore}",
        )

        clusterObject = getNetworkxClusterObject(
            graphObject=graph,
            partitionObject=partition.membership,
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

        if PLOT_FLAGS.get("LeidenIGraphClusters", False):
            plotClusterGraph(
                clusterObject=mergedClusterObject,
                title="IG-Leiden Cluster Visualization",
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
