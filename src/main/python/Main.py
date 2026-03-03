from pipeline.pipeline_controller import PipelineController

from main.python.pipeline.steps.preprocessing.data_processing.class_scoring_step import (
    ClassScoringStep,
)
from main.python.pipeline.steps.preprocessing.data_processing.graph_data_step import (
    DataGraphingStep,
)
from pipeline.steps.clustering.louvain.louvain_networkx_clustering_step import (
    LouvainNetworkxClusteringStep,
)
from pipeline.steps.clustering.leiden.leiden_igraph_clustering_step import (
    LeidenIGraphClusteringStep,
)
from pipeline.steps.clustering.louvain.louvain_sknetwork_clustering_step import (
    LouvainSKNetworkClusteringStep,
)
from pipeline.steps.clustering.leiden.leiden_sknetwork_clustering_step import (
    LeidenSKNetworkClusteringStep,
)


from pipeline.loaders.csv_data_loader import CSVDataLoader
from pipeline.savers.csv_data_saver import CSVDataSaver

pipeline = PipelineController()

fileName = "dependency-finder"

pipeline.add_step(
    ClassScoringStep(
        dataLoaderCLass=CSVDataLoader,
        dataSaverClass=CSVDataSaver,
        originalFileName=fileName,
        stepID="ClassScoringStep-0",
        stepInputsIDs=["DependencyExtractor-0"],
    )
)

pipeline.add_step(
    DataGraphingStep(
        dataLoaderCLass=CSVDataLoader,
        dataSaverClass=CSVDataSaver,
        originalFileName=fileName,
        stepID="DependencyGrapher-0",
        stepInputsIDs=["DependencyExtractor-0"],
    )
)

pipeline.add_step(
    LouvainSKNetworkClusteringStep(
        dataLoaderCLass=CSVDataLoader,
        dataSaverClass=CSVDataSaver,
        originalFileName=fileName,
        stepID="LouvainClusterer-0",
        stepInputsIDs=["DependencyGrapher-0"],
    )
)

pipeline.add_step(
    LeidenSKNetworkClusteringStep(
        dataLoaderCLass=CSVDataLoader,
        dataSaverClass=CSVDataSaver,
        originalFileName=fileName,
        stepID="LeidenClusterer-0",
        stepInputsIDs=["DependencyGrapher-0"],
    )
)

"""

pipeline.add_step(
    LouvainNetworkxClusteringStep(
        dataLoaderCLass=CSVDataLoader, 
        dataSaverClass=CSVDataSaver, 
        originalFileName=fileName,
        stepID="LouvainClusterer-0",
        stepInputsIDs=["DependencyGrapher-0"]
    )
)

pipeline.add_step(
    LeidenIGraphClusteringStep(
        dataLoaderCLass=CSVDataLoader, 
        dataSaverClass=CSVDataSaver, 
        originalFileName=fileName,
        stepID="LeidenClusterer-0",
        stepInputsIDs=["DependencyGrapher-0"]
    )
)

"""

pipeline.run()
