from base.pipeline_step import PipelineStep


class DataPreparationStep(PipelineStep):
    def __init__(
        self,
        dataLoaderCLass,
        dataSaverClass,
        originalFileName,
        step: str = "step1",
        previous_step: str = "step0",
    ):
        self.data_loader = dataLoaderCLass(
            step=previous_step, filename=originalFileName
        )
        self.data_saver = dataSaverClass(step=step, filename=originalFileName)

    def run(self, data):
        if data is not None:
            df = data
        else:
            df = self.data_loader.load()

        if df is None:
            raise ValueError("Data loading failed, no data to process.")

        self.data_saver.save(df)

        return df
