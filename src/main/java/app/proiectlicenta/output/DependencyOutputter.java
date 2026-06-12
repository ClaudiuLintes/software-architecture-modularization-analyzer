package app.proiectlicenta.dependencyProccessor.output;

import app.proiectlicenta.configs.objects.Config;
import app.proiectlicenta.dependencyProccessor.output.enums.OutputDependencyType;
import app.proiectlicenta.dependencyProccessor.output.objects.DependencyOutput;

public interface DependencyOutputter {
    void initialize(String sourceFilePath);
    void deinitialize();
    void outputToCSV(DependencyOutput dependencyOutput, OutputDependencyType outputDependencyType);
}
