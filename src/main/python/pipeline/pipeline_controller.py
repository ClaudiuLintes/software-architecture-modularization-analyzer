from utils.debug_utility import debug_print
from pipeline.base.pipeline_step import PipelineStep


class PipelineController:
    debugFlag = "PipelineController"

    def __init__(self):
        self.steps = []

    def add_step(self, step):
        self.steps.append(step)

    def add_steps(self, steps):
        self.steps.extend(steps)

    def run(self, data: dict | None = None, saveResults=True) -> dict:

        for idx, step in enumerate(self.steps):

            if not isinstance(step, PipelineStep):
                raise TypeError(
                    f"Provided step is not an instance of PipelineStep. Got {type(step)} instead."
                )

            debug_print(
                self.debugFlag, f"Running step {idx+1}: {step.__class__.__name__}"
            )

            data = step.run(data, saveResults=saveResults)

            if not isinstance(data, dict):
                raise TypeError(
                    f"Step {step.__class__.__name__} did not return a dictionary. Got {type(data)} instead."
                )

            debug_print(self.debugFlag, f"Completed step: {step.__class__.__name__}")
            debug_print(
                self.debugFlag,
                f"Data keys after step {step.__class__.__name__}: {list(data.keys())}",
            )

        debug_print(self.debugFlag, "Pipeline execution completed.")
        return data

    def run_single_step(
        self,
        step,
        data: dict | None = None,
        saveResults=True,
    ) -> dict:

        if not isinstance(step, PipelineStep):
            raise TypeError(
                f"Provided step is not an instance of PipelineStep. Got {type(step)} instead."
            )

        debug_print(self.debugFlag, f"Running single step: {step.__class__.__name__}")

        result = step.run(data, saveResults=saveResults)

        if not isinstance(result, dict):
            raise TypeError(
                f"Step {step.__class__.__name__} did not return a dictionary. Got {type(result)} instead."
            )

        debug_print(self.debugFlag, f"Completed single step: {step.__class__.__name__}")
        debug_print(
            self.debugFlag,
            f"Data keys after single step {step.__class__.__name__}: {list(result.keys())}",
        )

        return result
