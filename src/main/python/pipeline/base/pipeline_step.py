import pandas as pd
from pipeline.savers.csv_data_saver import CSVDataSaver
from pipeline.loaders.sql_data_loader import SQLDataLoader
from utils.config_loader import Config
from utils.debug_utility import debug_print
from utils.step_utility import getSimpleID, getSimpleIDList, removeSuffixFromKeys


class PipelineStep:
    def __init__(
        self,
        runID: int,
        dataLoaderClass,
        dataSaverClass,
        originalFileName,
        stepID: str,
        stepInputsIDs: list[str],
        fileType: str = "jar",
        saveResults: bool = True,
        loadFromPreviousStep: bool = True,
    ):
        self.stepID = stepID
        self.stepInputsIDs = stepInputsIDs
        self.fileName = originalFileName
        self.fileType = fileType

        self.data_loader = dataLoaderClass(
            stepIDs=stepInputsIDs,
            filename=self.fileName,
            runID=runID,
            filetype=self.fileType,
        )
        self.data_saver = dataSaverClass(stepID=stepID, filename=originalFileName)

        self.saveResults = saveResults
        self.loadFromPreviousStep = loadFromPreviousStep

        self.runID = runID

    def _addExtraInformationToDataframe(self, dataframe: pd.DataFrame, seed):
        if (
            isinstance(self.data_loader, SQLDataLoader)
            and self.data_loader.originRunID is not None
        ):
            dataframe["origin_run_id"] = self.data_loader.originRunID
        if seed is not None:
            dataframe.insert(0, "seed", seed)
        if "run_id" in dataframe:
            return dataframe
        dataframe.insert(0, "run_id", self.runID)
        return dataframe

    def step_load_data(
        self, data, expectedDataframes: list[str] = None
    ) -> dict[str, pd.DataFrame]:
        if data is not None and self.loadFromPreviousStep:
            if expectedDataframes is not None and not set(expectedDataframes).issubset(
                data.keys()
            ):
                raise ValueError(
                    f"Data dictionary is missing expected dependency types. Expected: {expectedDataframes}, Found: {list(data.keys())}"
                )
            dataframes = data
        else:
            dataframes = self.data_loader.load()

        if dataframes is None:
            raise ValueError("Data loading failed, no data to process.")

        return dataframes

    def step_load_graph_data(self, data):
        config = Config()

        dataframes = self.step_load_data(data)

        if getSimpleID(self.stepInputsIDs[0]) not in [
            "DependencyGrapher",
            "GraphSplitter",
        ]:
            raise ValueError(
                "The first stepInput of clustering steps must be the grapher (either FULL or SPLIT)"
            )
        fileSubnameKeys = list(
            config.get_file_subnames(getSimpleID(self.stepInputsIDs[0])).keys()
        )

        approvedGraphDF = None
        rejectedGraphDF = None

        approvedGraphDF = dataframes[fileSubnameKeys[0]]
        debugLoadText = (
            f"Loaded graph data for clustering ApprovedGraph : {approvedGraphDF.head(1)}",
        )
        if len(fileSubnameKeys) > 1:
            rejectedGraphDF = dataframes[fileSubnameKeys[1]]
            debugLoadText = f"Loaded graph data for clustering ApprovedGraph : {approvedGraphDF.head(1)} and RejectedGraph : {rejectedGraphDF.head(1)}"

        debug_print(
            "ClusteringUtility",
            debugLoadText,
        )

        return approvedGraphDF, rejectedGraphDF

    def step_save_data(self, dataframes, seed=None, append=False):
        if self.saveResults:
            for df in dataframes.values():
                self._addExtraInformationToDataframe(df, seed)
            if isinstance(self.data_saver, CSVDataSaver):
                self.data_saver.save(dataframes, append=append)
                return
            self.data_saver.save(dataframes)

    def run(self):
        raise NotImplementedError("Subclasses must implement this method")
