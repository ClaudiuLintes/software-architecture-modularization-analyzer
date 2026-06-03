package app.proiectlicenta.dependencyProccessor.javaLanguage.output;

import app.proiectlicenta.dependencyProccessor.javaLanguage.output.enums.OutputDependencyType;
import app.proiectlicenta.dependencyProccessor.javaLanguage.output.objects.DependencyOutput;

public interface DependencyOutputter {
    void initialize(String sourceFilePath);
    void deinitialize();
    void outputToCSV(DependencyOutput dependencyOutput, OutputDependencyType outputDependencyType);
}
