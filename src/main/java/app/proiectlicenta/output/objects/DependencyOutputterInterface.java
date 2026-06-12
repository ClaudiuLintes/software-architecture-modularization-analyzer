package app.proiectlicenta.output.objects;

import app.proiectlicenta.output.enums.OutputDependencyType;

public interface DependencyOutputterInterface {
    public void initialize(String sourceFilePath);
    public void deinitialize();
    public void output(DependencyOutput dependencyOutput, OutputDependencyType outputDependencyType);
}
