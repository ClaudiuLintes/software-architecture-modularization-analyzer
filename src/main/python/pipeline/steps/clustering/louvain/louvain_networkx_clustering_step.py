from pipeline.base.pipeline_step import PipelineStep
from utils.debug_utility import debug_print
from utils.debug_utility import PLOT_FLAGS
from utils.config_loader import Config
from utils.step_utility import getSimpleID, getSimpleIDList
from utils.clustering_utility import (
    plotClusterGraph,
    getNetworkxClusterObject,
    loadGraphData,
    addRejectedDataframeToCluster,
)
import pandas as pd
import networkx as nx
import community as community_louvain
import matplotlib.pyplot as plt


class LouvainNetworkxClusteringStep(PipelineStep):
    debugFlag = "NetworkXLouvainClusterer"

    def __init__(
        self,
        dataLoaderCLass,
        dataSaverClass,
        originalFileName,
        stepID: str = "NetworkXLouvainClusterer-0",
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

    def clusterDataWithLouvain(self, approvedGraphDF, rejectedGraphDF):
        graph = nx.Graph()
        for _, row in approvedGraphDF.iterrows():
            source = row["CurrentClassName"]
            destination = row["InboundClassName"]
            weight = row["finalScore"]
            graph.add_edge(source, destination, weight=weight)

        partition = community_louvain.best_partition(
            graph, weight="weight", resolution=1.0, random_state=self.seed
        )

        clusteredDF = pd.DataFrame(
            list(partition.items()), columns=["ClassName", "ClusterID"]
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
            clusterSeed=self.seed,
            stepID=self.fullStepID,
            modularity=modularityScore,
        )

        mergedClusterObject, newClusteredDF = addRejectedDataframeToCluster(
            clusterObject=clusterObject,
            clusteredDF=clusteredDF,
            rejectedGraphDF=rejectedGraphDF,
        )

        modularityScoreDF = mergedClusterObject.modularityScoreDF

        if PLOT_FLAGS.get("LouvainNetworkxClusters", False):
            plotClusterGraph(
                clusterObject=mergedClusterObject,
                title="NX-Louvain Cluster Visualization",
            )

        return newClusteredDF, modularityScoreDF

    def run(self, data, saveResults=True, loadFromPreviousStep=False):
        approvedGraphDF, rejectedGraphDF = loadGraphData(
            data_loader=self.data_loader,
            stepGraphInputIds=self.stepInputsIDs[0],
            data=data,
            loadFromPreviousStep=loadFromPreviousStep,
        )

        processedDependenciesDF, modularityScoreDF = self.clusterDataWithLouvain(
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
