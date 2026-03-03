class PipelineStep:
    debugFlag = "PipelineStep"

    def run(self):
        raise NotImplementedError("Subclasses must implement this method")
