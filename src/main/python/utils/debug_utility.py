DEBUG = False  # master switch

DEBUG_FLAGS = {
    "ClusteringUtility": True,
    "StepUtility": True,
    "PipelineController": True,
    "DataLoader": True,
    "DataSaver": True,
    "PipelineStep": True,
    "DataValidation": True,
    "DataCleaning": True,
    "DependencyExtractor": True,
    "ClassScoringStep": True,
    "DependencyGrapher": True,
    "GraphSplitter": True,
    "NetworkXLouvainClusterer": True,
    "SKNetworkLouvainClusterer": True,
    "IGraphLeidenClusterer": True,
    "SKNetworkLeidenClusterer": True,
}

PLOT_FLAGS = {
    "LouvainNetworkxClusters": False,
    "LouvainSKNetworkClusters": False,
    "LeidenIGraphClusters": False,
    "LeidenSKNetworkClusters": False,
}


def debug_print(flag_name: str, *args, **kwargs):
    if not DEBUG:
        return
    if not DEBUG_FLAGS.get(flag_name, False):
        return
    print(*args, **kwargs)
