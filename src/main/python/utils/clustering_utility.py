import pandas as pd
from scipy.sparse import csr_matrix
import networkx as nx
import igraph as ig
import numpy as np
import matplotlib.pyplot as plt
import community as community_louvain
from utils.debug_utility import debug_print

debugFlag = "ClusteringUtility"


class ClusterObject:
    def __init__(
        self,
        graph: nx.Graph,
        partition: dict,
        modularity: float,
        oldModularity: float | None = None,
    ):
        self.graph = graph
        self.partition = partition
        self.modularity = modularity
        self.oldModularity = oldModularity
        self.modularityScoreDF = pd.DataFrame({"ModularityScore": [modularity]})
        if oldModularity is not None:
            self.modularityScoreDF["OldModularityScore"] = oldModularity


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


def _convertToNetworkx(graph):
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

    if (graph, csr_matrix):
        newGraph = nx.from_scipy_sparse_array(graph)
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


def getNetworkxClusterObject(graphObject, partitionObject, modularity=None):
    graph = _convertToNetworkx(graph=graphObject)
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
        oldModularity=modularity,
    )
    debug_print(f"Created ClusterObject with modularity: f{clusterObject.modularity}")
    return clusterObject


def plotClusterGraph(clusterObject: ClusterObject, title="Cluster Visualization"):

    graph = clusterObject.graph
    partition = clusterObject.partition
    modularity = clusterObject.modularity
    oldModularity = clusterObject.oldModularity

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
        modularityText = (
            f"Modularity: {modularity:.4f}\nOldModularity: {oldModularity:.4f}"
        )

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
