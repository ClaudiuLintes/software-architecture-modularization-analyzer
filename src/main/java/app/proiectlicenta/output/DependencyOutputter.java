package app.proiectlicenta.output;

import app.proiectlicenta.configs.objects.Config;
import app.proiectlicenta.output.enums.OutputDependencyType;
import app.proiectlicenta.output.objects.DependencyOutput;
import app.proiectlicenta.output.objects.DependencyOutputterInterface;

public abstract class DependencyOutputter implements DependencyOutputterInterface {
    protected Config config;
    protected static long currentDependencyID = 0;
    public DependencyOutputter(Config config) {
        this.config = config;
    }
}
