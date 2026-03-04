DEBUG = True  # master switch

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
    "LouvainClusterer": True,
    "LeidenClusterer": True,
}

PLOT_FLAGS = {
    "LouvainNetworkxClusters": True,
    "LouvainSKNetworkClusters": True,
    "LeidenIGraphClusters": True,
    "LeidenSKNetworkClusters": True,
}


def debug_print(flag_name: str, *args, **kwargs):
    if not DEBUG:
        return
    if not DEBUG_FLAGS.get(flag_name, False):
        return
    print(*args, **kwargs)
