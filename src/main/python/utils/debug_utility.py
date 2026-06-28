import sys

DEBUG = False  # master switch

"""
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
    "ManualNetworkXClusterer": True,
    "NetworkXLouvainClusterer": True,
    "SKNetworkLouvainClusterer": True,
    "IGraphLeidenClusterer": True,
    "SKNetworkLeidenClusterer": True,
}
"""

DEBUG_FLAGS = {"ClusteringUtility": True}


PLOT_FLAGS = {
    "ManualNetworkxClusters": False,
    "LouvainNetworkxClusters": False,
    "LouvainSKNetworkClusters": False,
    "LeidenIGraphClusters": False,
    "LeidenSKNetworkClusters": False,
}

RED_CLI = "\033[31m"
YELLOW_CLI = "\033[33m"
RESET_CLI = "\033[0m"


def debug_print(flag_name: str, *args, **kwargs):
    if not DEBUG:
        return
    if not DEBUG_FLAGS.get(flag_name, False):
        return
    print(*args, **kwargs)


def warning_print(*args, **kwargs):
    print(f"{YELLOW_CLI}[WARNING]{RESET_CLI}", end=" ")
    print(*args, **kwargs)


def error_print(*args, exit_code=1, **kwargs):
    print(f"{RED_CLI}[ERROR]{RESET_CLI}", end=" ")
    print(*args, **kwargs)
    sys.exit(exit_code)
