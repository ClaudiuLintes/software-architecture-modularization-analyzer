from pipeline.base.pipeline_step import PipelineStep
from utils.config_loader import Config
from utils.step_utility import getSimpleID, getSimpleIDList
from utils.debug_utility import debug_print
from utils.debug_utility import PLOT_FLAGS
from utils.clustering_utility import (
    plotClusterGraph,
    getNetworkxClusterObject,
)
import pandas as pd
import leidenalg
import igraph as ig
import matplotlib.pyplot as plt
import numpy as np


class LeidenIGraphClusteringStep(PipelineStep):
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
        nodes = pd.unique(
            graphDataDF[["CurrentClassName", "InboundClassName"]].values.ravel()
        )
        nodes_index = {name: idx for idx, name in enumerate(nodes)}

        edges = [
            (nodes_index[row["CurrentClassName"]], nodes_index[row["InboundClassName"]])
            for _, row in graphDataDF.iterrows()
        ]

        weights = graphDataDF["finalScore"].tolist()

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
            modularity=modularityScore,
        )

        modularityScoreDF = clusterObject.modularityScoreDF

        if PLOT_FLAGS.get("LeidenIGraphClusters", False):
            plotClusterGraph(
                clusterObject=clusterObject,
                title="IG-Leiden Cluster Visualization",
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
