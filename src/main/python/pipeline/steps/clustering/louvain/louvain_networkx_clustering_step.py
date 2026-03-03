from pipeline.base.pipeline_step import PipelineStep
from utils.debug_utility import debug_print
from utils.debug_utility import PLOT_FLAGS
from utils.config_loader import Config
from utils.step_utility import getSimpleID, getSimpleIDList
from utils.clustering_utility import (
    plotClusterGraph,
    getNetworkxClusterObject,
)
import pandas as pd
import networkx as nx
import community as community_louvain
import matplotlib.pyplot as plt


class LouvainNetworkxClusteringStep(PipelineStep):
    debugFlag = "LouvainClusterer"

    def __init__(
        self,
        dataLoaderCLass,
        dataSaverClass,
        originalFileName,
        stepID: str = "LouvainClusterer-0",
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

    def clusterDataWithLouvain(self, graphDataDF):
        graph = nx.Graph()
        for _, row in graphDataDF.iterrows():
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
            modularity=modularityScore,
        )

        modularityScoreDF = clusterObject.modularityScoreDF

        if PLOT_FLAGS.get("LouvainNetworkxClusters", False):
            plotClusterGraph(
                clusterObject=clusterObject,
                title="NX-Louvain Cluster Visualization",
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

        processedDependenciesDF, modularityScoreDF = self.clusterDataWithLouvain(
            dependenciesDF
        )

        result = {}

        result["LouvainClusteredData"] = processedDependenciesDF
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
