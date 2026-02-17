from pipeline.base.pipeline_step import PipelineStep
from utils.config_loader import Config
from utils.debug_utility import debug_print
import pandas as pd

class ClassScoringStep(PipelineStep):
    debugFlag = "step1"
    def __init__(self, dataLoaderCLass, dataSaverClass, originalFileName, step: str = "step1", previous_step: str = "step0" ):
        self.fileName = originalFileName
        self.data_loader = dataLoaderCLass(step=previous_step, filename=self.fileName)
        self.data_saver = dataSaverClass(step=step, filename=originalFileName)

    def groupAndGetAddImportance(self, dependencies: dict[str, pd.DataFrame], uniqueMethodsScoreMultiplier=3, uniqueClassesScoreMultiplier=5):
        processed = {}
        
        # Process each dependency type separately and store the results the processed dictionary
        for dependencyType , dependencyDF in dependencies.items():
            processedDependenciesDF = (
            dependencyDF.groupby('CurrentClassName')
                .agg(
                    totalScore=(f"{dependencyType}DependencyScore","sum"),
                    uniqueMethodsScore=(f"{dependencyType}FeatureName","nunique"),
                    uniqueClassesScore=(f"{dependencyType}ClassName","nunique")
                ).reset_index()
            )
        
            processedDependenciesDF['uniqueMethodsScore'] = (
                processedDependenciesDF['uniqueMethodsScore'] * uniqueMethodsScoreMultiplier
            )
            
            processedDependenciesDF['uniqueClassesScore'] = (
                processedDependenciesDF['uniqueClassesScore'] * uniqueClassesScoreMultiplier
            )
            
            processedDependenciesDF['finalScore'] = (
                processedDependenciesDF['totalScore'] +
                processedDependenciesDF['uniqueMethodsScore']  +
                processedDependenciesDF['uniqueClassesScore'] 
            )
            
            processed[dependencyType] = processedDependenciesDF[["CurrentClassName", "finalScore"]].rename( columns={"finalScore": dependencyType} )
            
        # Merge the processed DataFrames for each dependency type on 'CurrentClassName'
        merged = None
        for dependencyType, processedDF in processed.items():
            if merged is None:
                merged = processedDF
            else:
                merged = pd.merge(merged, processedDF, on='CurrentClassName', how='outer')
        
        # Fill NaN values with 0 for classes that may not have certain dependency types    
        merged = merged.fillna(0)
        
        scoreRenameMap = {
            "Inbound": "ImportanceScore(Inbound)",
            "Outbound": "ComplexityScore(Outbound)",
            "Self": "SelfComplexityScore(Self)"
        }
        
        merged = merged.rename(columns=scoreRenameMap)
        
        return merged
    
    def run(self, data, saveResults=True, loadFromPreviousStep=False):
        config = Config()
        dependencies = {}
        expectedDependencyTypes = ["Inbound", "Outbound", "Self"]
        if data is not None and loadFromPreviousStep:
            if not expectedDependencyTypes.issubset(data.keys()):
                raise ValueError(f"Data dictionary is missing expected dependency types. Expected: {expectedDependencyTypes}, Found: {list(data.keys())}")
            dependencies = data
        else:
            dependencies["Inbound"] = self.data_loader.load(self.fileName+config.step0_file_subname("InboundDependencies"))
            dependencies["Outbound"] = self.data_loader.load(self.fileName+config.step0_file_subname("OutboundDependencies"))
            dependencies["Self"] = self.data_loader.load(self.fileName+config.step0_file_subname("SelfDependencies"))
            
        if dependencies is None:
            raise ValueError("Data loading failed, no data to process.")
        
        debug_print(self.debugFlag, f"Loaded dependencies for scoring: { {k: v.shape for k, v in dependencies.items()} }")
        
        processedDependenciesDF = self.groupAndGetAddImportance(dependencies)
        
        if saveResults:
            debug_print(self.debugFlag, f"Saving processed class scores with shape: {processedDependenciesDF.shape}")
            self.data_saver.save(processedDependenciesDF)
        
        result = {}
        
        result["ClassScores"] = processedDependenciesDF
        
        debug_print(self.debugFlag, f"Processed class scores with shape: {processedDependenciesDF.shape}")
        
        return result