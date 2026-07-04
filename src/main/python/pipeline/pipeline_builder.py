from pipeline.pipeline_controller import PipelineController

from pipeline.loaders.sql_data_loader import SQLDataLoader
from pipeline.savers.sql_data_saver import SQLDataSaver

from pipeline.steps.preprocessing.data_cleaning.data_cleaning_step import (
    DataCleaningStep,
)
from pipeline.steps.preprocessing.data_processing.class_scoring_step import (
    ClassScoringStep,
)
from pipeline.steps.preprocessing.data_processing.graph_data_step import (
    DataGraphingStep,
)
from pipeline.steps.preprocessing.data_processing.graph_splitter_step import (
    GraphSplitterStep,
)

from pipeline.steps.clustering.manual_clustering_step import (
    ManualNetworkxClusteringStep,
)

from pipeline.steps.clustering.louvain.louvain_networkx_clustering_step import (
    LouvainNetworkxClusteringStep,
)
from pipeline.steps.clustering.leiden.leiden_igraph_clustering_step import (
    LeidenIGraphClusteringStep,
)
from pipeline.steps.clustering.leiden.leiden_sknetwork_clustering_step import (
    LeidenSKNetworkClusteringStep,
)
from pipeline.steps.clustering.louvain.louvain_sknetwork_clustering_step import (
    LouvainSKNetworkClusteringStep,
)


def add_preprocessing_steps(
    pipeline: PipelineController,
    fileName: str,
    runID: int,
    fileType: str,
    savePreprocessData: bool = False,
    loadFromPreviousStep: bool = True,
    saveCleanData: bool = False,
):
    if savePreprocessData:
        saveCleanData = True
    step = DataCleaningStep(
        runID=runID,
        dataLoaderClass=SQLDataLoader,
        dataSaverClass=SQLDataSaver,
        originalFileName=fileName,
        fileType=fileType,
        stepID="DataCleaningStep-0",
        stepInputsIDs=["DependencyExtractor-0"],
        saveResults=saveCleanData,
        loadFromPreviousStep=False,
    )

    pipeline.add_step(step=step)

    step = ClassScoringStep(
        runID=runID,
        dataLoaderClass=SQLDataLoader,
        dataSaverClass=SQLDataSaver,
        originalFileName=fileName,
        fileType=fileType,
        stepID="ClassScoringStep-0",
        stepInputsIDs=["DataCleaningStep-0"],
        saveResults=savePreprocessData,
        loadFromPreviousStep=loadFromPreviousStep,
    )

    pipeline.add_step(step=step)

    step = DataGraphingStep(
        runID=runID,
        dataLoaderClass=SQLDataLoader,
        dataSaverClass=SQLDataSaver,
        originalFileName=fileName,
        fileType=fileType,
        stepID="DependencyGrapher-0",
        stepInputsIDs=["DataCleaningStepInboundOnly-0"],
        saveResults=savePreprocessData,
        loadFromPreviousStep=loadFromPreviousStep,
    )

    pipeline.add_step(step=step)

    step = GraphSplitterStep(
        runID=runID,
        dataLoaderClass=SQLDataLoader,
        dataSaverClass=SQLDataSaver,
        originalFileName=fileName,
        fileType=fileType,
        stepID="GraphSplitter-0",
        stepInputsIDs=["ClassScoringStep-0", "DependencyGrapher-0"],
        saveResults=savePreprocessData,
        loadFromPreviousStep=loadFromPreviousStep,
    )

    pipeline.add_step(step=step)
    return pipeline


def add_clustering_steps(
    pipeline: PipelineController,
    fileName: str,
    fileType: str,
    runID: int,
    startingSeed: int,
    numberOfSeeds: int,
    saveClusterData: bool = True,
    saveClusterResults: bool = True,
    loadFromPreviousStep: bool = True,
):
    steps = []

    step = ManualNetworkxClusteringStep(
        runID=runID,
        dataLoaderClass=SQLDataLoader,
        dataSaverClass=SQLDataSaver,
        originalFileName=fileName,
        fileType=fileType,
        stepID="ManualNetworkXClusterer",
        stepInputsIDs=["DependencyGrapher-0"],
        saveResults=saveClusterData,
        saveClusterResults=saveClusterResults,
        loadFromPreviousStep=loadFromPreviousStep,
    )

    steps.append(step)

    for seedIdx in range(startingSeed, startingSeed + numberOfSeeds):

        step = LouvainNetworkxClusteringStep(
            runID=runID,
            dataLoaderClass=SQLDataLoader,
            dataSaverClass=SQLDataSaver,
            originalFileName=fileName,
            fileType=fileType,
            stepID="NetworkXLouvainClusterer",
            stepInputsIDs=["DependencyGrapher-0"],
            seed=seedIdx,
            saveResults=saveClusterData,
            saveClusterResults=saveClusterResults,
            loadFromPreviousStep=loadFromPreviousStep,
        )

        steps.append(step)

        step = LouvainSKNetworkClusteringStep(
            runID=runID,
            dataLoaderClass=SQLDataLoader,
            dataSaverClass=SQLDataSaver,
            originalFileName=fileName,
            fileType=fileType,
            stepID="SKNetworkLouvainClusterer",
            stepInputsIDs=["DependencyGrapher-0"],
            seed=seedIdx,
            saveResults=saveClusterData,
            saveClusterResults=saveClusterResults,
            loadFromPreviousStep=loadFromPreviousStep,
        )

        steps.append(step)

        step = LeidenIGraphClusteringStep(
            runID=runID,
            dataLoaderClass=SQLDataLoader,
            dataSaverClass=SQLDataSaver,
            originalFileName=fileName,
            fileType=fileType,
            stepID="IGraphLeidenClusterer",
            stepInputsIDs=["DependencyGrapher-0"],
            seed=seedIdx,
            saveResults=saveClusterData,
            saveClusterResults=saveClusterResults,
            loadFromPreviousStep=loadFromPreviousStep,
        )

        steps.append(step)

        step = LeidenSKNetworkClusteringStep(
            runID=runID,
            dataLoaderClass=SQLDataLoader,
            dataSaverClass=SQLDataSaver,
            originalFileName=fileName,
            fileType=fileType,
            stepID="SKNetworkLeidenClusterer",
            stepInputsIDs=["DependencyGrapher-0"],
            seed=seedIdx,
            saveResults=saveClusterData,
            saveClusterResults=saveClusterResults,
            loadFromPreviousStep=loadFromPreviousStep,
        )

        steps.append(step)

        step = LouvainNetworkxClusteringStep(
            runID=runID,
            dataLoaderClass=SQLDataLoader,
            dataSaverClass=SQLDataSaver,
            originalFileName=fileName,
            fileType=fileType,
            stepID="NetworkXLouvainClusterer",
            stepInputsIDs=["GraphSplitter-0"],
            seed=seedIdx,
            saveResults=saveClusterData,
            saveClusterResults=saveClusterResults,
            loadFromPreviousStep=loadFromPreviousStep,
        )

        steps.append(step)

        step = LouvainSKNetworkClusteringStep(
            runID=runID,
            dataLoaderClass=SQLDataLoader,
            dataSaverClass=SQLDataSaver,
            originalFileName=fileName,
            fileType=fileType,
            stepID="SKNetworkLouvainClusterer",
            stepInputsIDs=["GraphSplitter-0"],
            seed=seedIdx,
            saveResults=saveClusterData,
            saveClusterResults=saveClusterResults,
            loadFromPreviousStep=loadFromPreviousStep,
        )

        steps.append(step)

        step = LeidenIGraphClusteringStep(
            runID=runID,
            dataLoaderClass=SQLDataLoader,
            dataSaverClass=SQLDataSaver,
            originalFileName=fileName,
            fileType=fileType,
            stepID="IGraphLeidenClusterer",
            stepInputsIDs=["GraphSplitter-0"],
            seed=seedIdx,
            saveResults=saveClusterData,
            saveClusterResults=saveClusterResults,
            loadFromPreviousStep=loadFromPreviousStep,
        )

        steps.append(step)

        step = LeidenSKNetworkClusteringStep(
            runID=runID,
            dataLoaderClass=SQLDataLoader,
            dataSaverClass=SQLDataSaver,
            originalFileName=fileName,
            fileType=fileType,
            stepID="SKNetworkLeidenClusterer",
            stepInputsIDs=["GraphSplitter-0"],
            seed=seedIdx,
            saveResults=saveClusterData,
            saveClusterResults=saveClusterResults,
            loadFromPreviousStep=loadFromPreviousStep,
        )

        steps.append(step)

    pipeline.add_clustering_steps(steps)

    print(
        f"Added {len(steps)} clustering steps to pipeline for seeds: [{startingSeed} - {startingSeed+numberOfSeeds-1}]"
    )
    return pipeline
