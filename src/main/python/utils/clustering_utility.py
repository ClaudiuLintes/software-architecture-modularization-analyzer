import pandas as pd
from scipy.sparse import csr_matrix
import networkx as nx
import igraph as ig
import numpy as np
import matplotlib.pyplot as plt
import community as community_louvain
from utils.config_loader import Config
from utils.debug_utility import debug_print

config = Config()
debugFlag = "ClusteringUtility"


class ClusterObject:
    def __init__(
        self,
        graph: nx.Graph,
        partition: dict,
        modularity: float,
        dataframeStepID: str = "DefaultStepID",
        clusterSeed: int = 0,
        clusterType: str = "FULL",
        oldModularity: float | None = None,
        algModularity: float | None = None,
    ):
        self.graph = graph
        self.partition = partition
        self.clusterType = clusterType
        self.modularity = modularity
        self.oldModularity = oldModularity
        self.algModularity = algModularity
        self.modularityScoreDF = pd.DataFrame(
            {
                "StepID": [dataframeStepID],
                "ClusterType": [clusterType],
                "ClusterSeed": [clusterSeed],
                "ModularityScore": [modularity],
                "AlgorithmModularityScore": None,
                "WithoutManualModularityScore": None,
            }
        )
        if oldModularity is not None:
            self.modularityScoreDF["WithoutManualModularityScore"] = oldModularity
        if algModularity is not None:
            self.modularityScoreDF["AlgorithmModularityScore"] = algModularity

    def updatemodularityScoreDF(self):
        self.modularityScoreDF["ClusterType"] = self.clusterType
        self.modularityScoreDF["ModularityScore"] = self.modularity
        if self.oldModularity is not None:
            self.modularityScoreDF["WithoutManualModularityScore"] = self.oldModularity
        if self.algModularity is not None:
            self.modularityScoreDF["AlgorithmModularityScore"] = self.algModularity


def loadGraphData(data_loader, stepGraphInputIds, data, loadFromPreviousStep=False):
    if data is not None and loadFromPreviousStep:
        dependencies = data
    else:
        dependencies = data_loader.load()

    if dependencies is None:
        raise ValueError("Data loading failed, no data to process.")

    fileSubnameKeys = list(config.get_file_subnames(stepGraphInputIds).keys())

    approvedGraphDF = None
    rejectedGraphDF = None

    approvedGraphDF = dependencies[fileSubnameKeys[0]]
    debugLoadText = (
        f"Loaded graph data for clustering ApprovedGraph : {approvedGraphDF.head(1)}",
    )
    if len(fileSubnameKeys) > 1:
        rejectedGraphDF = dependencies[fileSubnameKeys[1]]
        debugLoadText = f"Loaded graph data for clustering ApprovedGraph : {approvedGraphDF.head(1)} and RejectedGraph : {rejectedGraphDF.head(1)}"

    debug_print(
        debugFlag,
        debugLoadText,
    )

    return approvedGraphDF, rejectedGraphDF


def dataFrameToSKNetworkMatrix(
    dataframe, sourceColomn, targetColumn, weightColumn=None
):
    nodes = sorted(set(dataframe[sourceColomn]).union(set(dataframe[targetColumn])))
    nodeIndex = {node: idx for idx, node in enumerate(nodes)}

    row = dataframe[sourceColomn].map(nodeIndex).to_numpy()
    column = dataframe[targetColumn].map(nodeIndex).to_numpy()
    data = dataframe[weightColumn].to_numpy()

    n = len(nodes)
    adjacencyMatrix = csr_matrix((data, (row, column)), shape=(n, n))

    return adjacencyMatrix, nodes, nodeIndex


def labelsToDataFrame(
    nodes, labels, nodeColumnName: str = "ClassName", columnName: str = "ClusterID"
):
    return pd.DataFrame({nodeColumnName: nodes, columnName: labels})


def _convertToNetworkx(graph, nodeNames=None):
    if isinstance(graph, nx.Graph):
        return graph

    if isinstance(graph, ig.Graph):
        newGraph = nx.Graph()
        edges = graph.get_edgelist()
        newGraph.add_edges_from(edges)
        if "name" in graph.vs.attributes():
            mapping = {i: graph.vs[i]["name"] for i in range(graph.vcount())}
            newGraph = nx.relabel_nodes(newGraph, mapping)
        return newGraph

    if isinstance(graph, csr_matrix):
        newGraph = nx.from_scipy_sparse_array(graph)

        if nodeNames is not None:
            mapping = {i: name for i, name in enumerate(nodeNames)}
            newGraph = nx.relabel_nodes(newGraph, mapping)

        return newGraph

    raise TypeError(f"Couldn't convert graph, unsupported graph type: {type(graph)}")


def _normalizePartition(graph, partition):
    # Transform simple label list (labels) into a dictionary
    if isinstance(partition, dict):
        return partition
    if isinstance(partition, (list, tuple, np.ndarray)):
        return {node: cid for node, cid in zip(graph.nodes(), partition)}
    raise TypeError(
        f"Partition must be dictionary or list or numpy.ndarray, type: {type(partition)} is unsupported"
    )


def getNetworkxClusterObject(
    graphObject,
    partitionObject,
    clusterSeed=1,
    stepID="DefaultStepID",
    modularity=None,
    nodeNames=None,
):
    graph = _convertToNetworkx(graph=graphObject, nodeNames=nodeNames)
    partition = _normalizePartition(graph=graph, partition=partitionObject)
    pythonDefaultModularity = community_louvain.modularity(
        partition, graph, weight="weight"
    )
    if modularity is not None and modularity != pythonDefaultModularity:
        debug_print(
            f"Modularity for graph {type(graphObject)} with partition {type(partitionObject)} differs from pythonDefaultModularity (community_louvain): {modularity} != {pythonDefaultModularity}"
        )
    clusterObject = ClusterObject(
        graph=graph,
        partition=partition,
        modularity=pythonDefaultModularity,
        dataframeStepID=stepID,
        clusterSeed=clusterSeed,
        algModularity=modularity,
    )
    debug_print(f"Created ClusterObject with modularity: f{clusterObject.modularity}")

    clusterObject.updatemodularityScoreDF()

    return clusterObject


def _getRejectedDataframe(clusteredDF, rejectedGraphDF, levels=3):
    knownClusters = clusteredDF[["ClassName", "ClusterID"]].drop_duplicates()

    processedDataframeParts = []

    currentRejectedDF = rejectedGraphDF.drop(
        columns=["totalScore", "uniqueMethodsScore"]
    )

    for i in range(levels):
        # Stop if we don't have any rejected classes left or we reach the level limit
        if currentRejectedDF.empty:
            break

        mergedDF = currentRejectedDF.merge(
            knownClusters.rename(columns={"ClassName": "InboundClassName"}),
            on="InboundClassName",
            how="left",
        )

        foundCondition = mergedDF["ClusterID"].notna()
        currentFound = mergedDF[foundCondition].copy()
        currentRejectedDF = mergedDF[~foundCondition].drop(columns=["ClusterID"])

        # Stop if we don't find anything
        if currentFound.empty:
            break

        debug_print(
            debugFlag,
            f"At level {i} | Found {len(currentFound)} classes | Rejected {len(currentRejectedDF)} classes",
        )

        # Get Clusterscore for each cluster for each class
        currentFound["clusterScore"] = currentFound.groupby(
            ["CurrentClassName", "ClusterID"]
        )["finalScore"].transform("sum")

        # Keep only the clusters with biggest score
        maxClusterScores = currentFound.groupby("CurrentClassName")[
            "clusterScore"
        ].transform("max")
        topClustersDF = currentFound[currentFound["clusterScore"] == maxClusterScores]

        # Keep only the row/rows with strongest dependency (neighbours)
        maxScores = topClustersDF.groupby(["CurrentClassName", "ClusterID"])[
            "finalScore"
        ].transform("max")
        processedCurrentDF = topClustersDF[
            topClustersDF["finalScore"] == maxScores
        ].reset_index(drop=True)

        # Save the result from this level
        processedDataframeParts.append(processedCurrentDF)

        newClusters = (
            processedCurrentDF[["CurrentClassName", "ClusterID"]]
            .rename(columns={"CurrentClassName": "ClassName"})
            .drop_duplicates()
        )

        knownClusters = pd.concat([knownClusters, newClusters]).drop_duplicates(
            subset=["ClassName"]
        )
    if not processedDataframeParts:
        return None
    return pd.concat(processedDataframeParts).reset_index(drop=True), knownClusters


def addRejectedDataframeToCluster(
    clusterObject: ClusterObject, clusteredDF, rejectedGraphDF=None
):
    if rejectedGraphDF is None:
        return clusterObject, clusteredDF

    processedRejectedDF, newClusteredDF = _getRejectedDataframe(
        clusteredDF=clusteredDF, rejectedGraphDF=rejectedGraphDF
    )

    for _, row in processedRejectedDF.iterrows():
        source = row["CurrentClassName"]
        destination = row["InboundClassName"]
        weight = row["finalScore"]
        clusterID = row["ClusterID"]

        clusterObject.graph.add_edge(source, destination, weight=weight)

        clusterObject.partition[source] = clusterID

    graph = clusterObject.graph
    partition = clusterObject.partition

    clusterObject.oldModularity = clusterObject.modularity

    clusterObject.modularity = community_louvain.modularity(
        partition, graph, weight="weight"
    )

    clusterObject.clusterType = "SPLIT"

    clusterObject.updatemodularityScoreDF()

    return clusterObject, newClusteredDF


def plotClusterGraph(clusterObject: ClusterObject, title="Cluster Visualization"):

    graph = clusterObject.graph
    partition = clusterObject.partition
    modularity = clusterObject.modularity
    oldModularity = clusterObject.oldModularity
    algModularity = clusterObject.algModularity

    pos = nx.spring_layout(graph, seed=42)
    cluster_ids = [partition[node] for node in graph.nodes()]

    num_clusters = max(cluster_ids) + 1
    cmap = plt.cm.get_cmap("tab20", num_clusters)

    plt.figure(figsize=(12, 8))

    nx.draw_networkx_nodes(
        graph,
        pos,
        node_color=cluster_ids,
        cmap=cmap,
        node_size=80,
        linewidths=0.5,
        edgecolors="black",
    )

    nx.draw_networkx_edges(graph, pos, alpha=0.3, width=0.5)

    modularityText = f"Modularity: {modularity:.4f}"

    if oldModularity is not None and oldModularity != modularity:
        modularityText = modularityText + f"\nOldModularity: {oldModularity:.4f}"

    if algModularity is not None and algModularity != modularity:
        modularityText = modularityText + f"\nAlgorithmModularity: {algModularity:.4f}"

    plt.title(title, fontsize=16)
    plt.text(
        0.02,
        0.98,
        modularityText,
        transform=plt.gca().transAxes,
        fontsize=12,
        verticalalignment="top",
    )
    plt.axis("off")
    plt.tight_layout()
    plt.show()
