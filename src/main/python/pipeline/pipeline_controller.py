from utils.debug_utility import debug_print

class PipelineController:
    def __init__(self):
        self.steps = []
        
    def add_step(self, step):
        self.steps.append(step)

    def run(self,data: dict | None = None,saveResults=True) -> dict:
        
        for idx,step in enumerate(self.steps):
            
            debug_print("pipeline", f"Running step {idx+1}: {step.__class__.__name__}")
           
            data = step.run(data, saveResults=saveResults)
            
            if not isinstance(data, dict):
                raise TypeError(f"Step {step.__class__.__name__} did not return a dictionary. Got {type(data)} instead.")
            
            debug_print("pipeline", f"Completed step: {step.__class__.__name__}")
            debug_print("pipeline", f"Data keys after step {step.__class__.__name__}: {list(data.keys())}")
            
        debug_print("pipeline", "Pipeline execution completed.")
        return data