from pipeline.base.pipeline_step import PipelineStep
from utils.debug_utility import debug_print

class DataGraphingStep(PipelineStep):
    debugFlag = "step2"
    def __init__(self, dataLoaderCLass, dataSaverClass, originalFileName, step: str = "step2", previous_step: str = "step0" ):
        self.fileName = originalFileName+"InboundDependencies"
        self.data_loader = dataLoaderCLass(step=previous_step, filename=self.fileName)
        self.data_saver = dataSaverClass(step=step, filename=originalFileName)

    def groupAndGraphData(self, dependenciesDF, dependencyIdentifier="Inbound", uniqueMethodsScoreMultiplier=3):
        processedDependenciesDF = (
        dependenciesDF.groupby(['CurrentClassName',f"{dependencyIdentifier}ClassName"])
            .agg(
                totalScore=(f"{dependencyIdentifier}DependencyScore","sum"),
                uniqueMethodsScore=(f"{dependencyIdentifier}FeatureName","nunique"),
            ).reset_index()
        )
    
        processedDependenciesDF['uniqueMethodsScore'] = (
            processedDependenciesDF['uniqueMethodsScore'] * uniqueMethodsScoreMultiplier
        )
    
        
        processedDependenciesDF['finalScore'] = (
            processedDependenciesDF['totalScore'] +
            processedDependenciesDF['uniqueMethodsScore']
        )
        
        return processedDependenciesDF
    
    def run(self, data, saveResults=True, loadFromPreviousStep=False):
        if data is not None and loadFromPreviousStep:
            dependenciesDF = data
        else:
            dependenciesDF = self.data_loader.load()
            
        if dependenciesDF is None:
            raise ValueError("Data loading failed, no data to process.")
        
        debug_print(self.debugFlag, f"Loaded dependencies for graphing with shape: {dependenciesDF.shape}")
        
        processedDependenciesDF = self.groupAndGraphData(dependenciesDF)
        
        if saveResults:
            debug_print(self.debugFlag, f"Saving processed graph data with shape: {processedDependenciesDF.shape}")
            self.data_saver.save(processedDependenciesDF)
            
        result = {}
        
        result["GraphData"] = processedDependenciesDF
        
        debug_print(self.debugFlag, f"Processed graph data with shape: {processedDependenciesDF.shape}")
        
        return result