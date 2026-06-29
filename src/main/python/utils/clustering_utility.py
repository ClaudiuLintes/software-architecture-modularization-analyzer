import pandas as pd
from scipy.sparse import csr_matrix
import networkx as nx
import igraph as ig
import numpy as np
import matplotlib.pyplot as plt
import community as community_louvain
import leidenalg
from sknetwork.clustering import Louvain
from sknetwork.clustering import Leiden
from pathlib import Path
from utils.config_loader import Config
from utils.step_utility import getSimpleID
from utils.debug_utility import debug_print, warning_print
from utils.paths import PROJECT_ROOT

config = Config()
debugFlag = "ClusteringUtility"


class ClusterObject:
    def __init__(
        self,
        graph: nx.Graph,
        partition: dict,
        modularity: float,
        clusterAlgorithm: str = "DefaultAlgorithm",
        clusterType: str = "FULL",
        oldModularity: float | None = None,
        algModularity: float | None = None,
    ):
        self.graph = graph
        self.partition = partition
        self.clusterAlgorithm = clusterAlgorithm
        self.clusterType = clusterType
        self.modularity = modularity
        self.oldModularity = oldModularity
        self.algModularity = algModularity
        self.modularityScoreDF = pd.DataFrame(
            {
                "cluster_algorithm": [clusterAlgorithm],
                "cluster_graph_mode": [clusterType],
                "modularity_score": [modularity],
                "algorithm_modularity_score": None,
                "without_manual_clustering_modularity_score": None,
            }
        )
        if oldModularity is not None:
            self.modularityScoreDF["without_manual_clustering_modularity_score"] = (
                oldModularity
            )
        if algModularity is not None:
            self.modularityScoreDF["algorithm_modularity_score"] = algModularity

    def updatemodularityScoreDF(self):
        self.modularityScoreDF["cluster_graph_mode"] = self.clusterType
        self.modularityScoreDF["modularity_score"] = self.modularity
        if self.oldModularity is not None:
            self.modularityScoreDF["without_manual_clustering_modularity_score"] = (
                self.oldModularity
            )
        if self.algModularity is not None:
            self.modularityScoreDF["algorithm_modularity_score"] = self.algModularity


def getClusterAlgorithmFromStepID(
    stepID: str,
):
    simpleID = getSimpleID(stepID=stepID)

    dictionary = {
        "ManualNetworkXClusterer": "Default-Cluster",
        "NetworkXLouvainClusterer": "NetworkX-Louvain",
        "SKNetworkLouvainClusterer": "IGraph-Leiden",
        "IGraphLeidenClusterer": "SKNetwork-Louvain",
        "SKNetworkLeidenClusterer": "SKNetwork-Leiden",
    }

    return dictionary[simpleID]


def getClusterGraphModeFromStepIDs(
    stepID: str,
    stepInputID: str,
):
    simpleID = getSimpleID(stepID=stepID)
    simpleInputID = getSimpleID(stepID=stepInputID)

    dictionary = {
        "DependencyGrapher": "FULL",
        "GraphSplitter": "SPLIT",
    }

    if simpleID == "ManualNetworkXClusterer":
        return "DEFAULT"
    else:
        return dictionary[simpleInputID]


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
    nodes, labels, nodeColumnName: str = "class_name", columnName: str = "cluster_id"
):
    return pd.DataFrame({nodeColumnName: nodes, columnName: labels})


def _convertToNetworkx(graph, nodeNames=None):
    if isinstance(graph, nx.Graph):
        return graph

    if isinstance(graph, ig.Graph):
        sparse_matrix = graph.get_adjacency_sparse(attribute="weight")
        node_names = graph.vs["name"] if "name" in graph.vs.attributes() else None
        return _convertToNetworkx(graph=sparse_matrix, nodeNames=node_names)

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
    clusterAlgorithm="DefaultAlgorithm",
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
        clusterAlgorithm=clusterAlgorithm,
        algModularity=modularity,
    )
    debug_print(f"Created ClusterObject with modularity: f{clusterObject.modularity}")

    clusterObject.updatemodularityScoreDF()

    return clusterObject


def _reAddRejectedDataframe(
    clusteredDF,
    approvedGraphDF,
    rejectedGraphDF,
    levels=50,
):
    # Initialization of the 3 main datastructures, simple clusterDF, entire graph and set of all the nodes inside the graph
    knownClusteredDF = clusteredDF[["class_name", "cluster_id"]].copy()
    fullGraphDF = pd.concat([approvedGraphDF, rejectedGraphDF], ignore_index=True)
    allNodes = set(fullGraphDF["current_class_name"].unique()) | set(
        fullGraphDF["dependency_class_name"].unique()
    )

    # Main Loop used for the situation when there are unclustered nodes (isolated islands)
    while True:
        # The base limited level loop that goes through all the edges and readds the cluster_id based on the general cluster_id score, picking the biggest one
        for level in range(levels):
            knownNodeMap = dict(
                zip(knownClusteredDF["class_name"], knownClusteredDF["cluster_id"])
            )
            unassignedNodes = allNodes - set(knownNodeMap.keys())

            # Stop this level execution if everything is clustered
            if not unassignedNodes:
                break

            # Map known clusters to both sides of all edges
            clusteredEdges = fullGraphDF.copy()
            clusteredEdges["current_cluster"] = clusteredEdges[
                "current_class_name"
            ].map(knownNodeMap)
            clusteredEdges["dependency_cluster"] = clusteredEdges[
                "dependency_class_name"
            ].map(knownNodeMap)

            # Bidirectional voting aggregation

            # Get possible outbound uses of rejected classes
            # [eg. Teacher -> GradingBook,Course ,Teacher uses approved nodes,
            # where Teacher is current_class_name in removedDF leading to connections]
            outboundPull = clusteredEdges[
                clusteredEdges["current_cluster"].isna()
                & clusteredEdges["dependency_cluster"].notna()
            ].copy()
            outboundVotes = (
                outboundPull.groupby(["current_class_name", "dependency_cluster"])[
                    "final_score"
                ]
                .sum()
                .reset_index()
            )
            outboundVotes.columns = ["class_name", "cluster_id", "cluster_vote_weight"]

            # Get possible removed abstracts and utilites for approved objects [eg. Staff <- Teacher,
            # Staff's only use, where Staff in current_class_name in removedDF]
            inboundPull = clusteredEdges[
                clusteredEdges["dependency_cluster"].isna()
                & clusteredEdges["current_cluster"].notna()
            ].copy()
            inboundVotes = (
                inboundPull.groupby(["dependency_class_name", "current_cluster"])[
                    "final_score"
                ]
                .sum()
                .reset_index()
            )
            inboundVotes.columns = ["class_name", "cluster_id", "cluster_vote_weight"]

            combinedVotes = pd.concat([outboundVotes, inboundVotes], ignore_index=True)

            # If standard expansion has stalled out on this wave, break out to check for islands
            if combinedVotes.empty:
                break

            totalVotes = (
                combinedVotes.groupby(["class_name", "cluster_id"])[
                    "cluster_vote_weight"
                ]
                .sum()
                .reset_index()
            )
            idxMax = totalVotes.groupby("class_name")["cluster_vote_weight"].idxmax()
            newAssignedNodes = totalVotes.loc[
                idxMax, ["class_name", "cluster_id"]
            ].copy()

            knownClusteredDF = pd.concat(
                [knownClusteredDF, newAssignedNodes], ignore_index=True
            )

        # Starting the isolation node verification & recovery

        # Check if there are any remaining unassigned nodes
        currentMappedNodes = set(knownClusteredDF["class_name"].unique())
        strandedNodes = allNodes - currentMappedNodes

        # If we don't have any strandedNodes we finnaly stop
        if not strandedNodes:
            break

        # Discover the highest cluster ID currently used across the framework
        currentMaxID = 0
        if not knownClusteredDF.empty:
            currentMaxID = int(knownClusteredDF["cluster_id"].max())
        newIslandID = currentMaxID + 1

        # Pick the first stranded node to act as a rootNode for this disconnected island
        rootNode = list(strandedNodes)[0]

        # Add the starting rootNode into the cluster tracking array
        newIslandDF = pd.DataFrame(
            [{"class_name": rootNode, "cluster_id": newIslandID}]
        )
        knownClusteredDF = pd.concat([knownClusteredDF, newIslandDF], ignore_index=True)

        debug_print(
            debugFlag,
            f"[Island Discovery] Added a rootNode as a start to an island '{rootNode}' into a brand new cluster with ClusterID [{newIslandID}]",
        )
        # Then the main loop continues, entering the for loop againg to find neighbours for the new island rootNode, and after find other possible islands

    final_node_map = dict(
        zip(knownClusteredDF["class_name"], knownClusteredDF["cluster_id"])
    )

    finalGraphDF = fullGraphDF.copy()
    finalGraphDF["current_cluster_id"] = finalGraphDF["current_class_name"].map(
        final_node_map
    )
    finalGraphDF["dependency_cluster_id"] = finalGraphDF["dependency_class_name"].map(
        final_node_map
    )

    debug_print(debugFlag, f"\n--- Manual Node Readding Complete ---")
    debug_print(debugFlag, f"Total Graph System Nodes: {len(allNodes)}")
    debug_print(
        debugFlag,
        f"Final Mapped Cluster Count: {knownClusteredDF['cluster_id'].nunique()}",
    )

    finalGraphDF = finalGraphDF.rename(columns={"current_cluster_id": "cluster_id"})

    outputColumns = [
        "current_class_name",
        "dependency_class_name",
        "final_score",
        "cluster_id",
    ]

    finalGraphDF = finalGraphDF[outputColumns].copy()

    return finalGraphDF, knownClusteredDF


def addRejectedDataframeToCluster(
    clusterObject: ClusterObject,
    clusteredDF,
    approvedGraphDF,
    rejectedGraphDF=None,
):

    if rejectedGraphDF is None:
        if clusterObject.clusterAlgorithm == "Default-Cluster":
            clusteredDF.insert(0, "cluster_algorithm", clusterObject.clusterAlgorithm)
            clusterObject.clusterType = "DEFAULT"
            clusteredDF.insert(1, "cluster_graph_mode", "DEFAULT")
            clusterObject.updatemodularityScoreDF()
            return clusterObject, clusteredDF
        clusteredDF.insert(0, "cluster_algorithm", clusterObject.clusterAlgorithm)
        clusterObject.clusterType = "FULL"
        clusteredDF.insert(1, "cluster_graph_mode", "FULL")
        clusterObject.updatemodularityScoreDF()
        return clusterObject, clusteredDF

    processedRejectedDF, newClusteredDF = _reAddRejectedDataframe(
        clusteredDF=clusteredDF,
        approvedGraphDF=approvedGraphDF,
        rejectedGraphDF=rejectedGraphDF,
    )

    for _, row in processedRejectedDF.iterrows():
        source = row["current_class_name"]
        destination = row["dependency_class_name"]
        weight = row["final_score"]

        clusterObject.graph.add_edge(source, destination, weight=weight)

    for _, row in newClusteredDF.iterrows():
        node_name = row["class_name"]
        clusterID = row["cluster_id"]

        clusterObject.partition[node_name] = int(clusterID)

    graph = clusterObject.graph
    partition = clusterObject.partition

    clusterObject.oldModularity = clusterObject.modularity

    clusterObject.modularity = community_louvain.modularity(
        partition, graph, weight="weight"
    )

    clusterObject.clusterType = "SPLIT"

    clusterObject.updatemodularityScoreDF()

    newClusteredDF.insert(0, "cluster_algorithm", clusterObject.clusterAlgorithm)
    newClusteredDF.insert(1, "cluster_graph_mode", "SPLIT")

    return clusterObject, newClusteredDF


def plotClusterGraph(clusterObject: ClusterObject, title="Cluster Visualization"):

    graph = clusterObject.graph
    partition = clusterObject.partition
    modularity = clusterObject.modularity
    oldModularity = clusterObject.oldModularity
    algModularity = clusterObject.algModularity

    pos = nx.spring_layout(graph, seed=42)
    cluster_ids = [int(partition[node]) for node in graph.nodes()]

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
