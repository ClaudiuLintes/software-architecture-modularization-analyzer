package app.proiectlicenta.dependencyProccessor.output.objects;

import app.proiectlicenta.configs.objects.Config;
import app.proiectlicenta.dependencyProccessor.output.enums.DependencyType;

public class DependencyOutput {
    private final String currentClassName;
    private final String dependencyClassName;
    private final String dependencyType;
    private final Double dependencyScore;
    private final DependencyType dependencyFeatureType;
    private final String dependencyFeatureName;

    public DependencyOutput(Config config, String currentClassName, String dependencyClassName, String dependencyType, DependencyType dependencyFeatureType, String dependencyFeatureName) {
        this.currentClassName = currentClassName;
        this.dependencyClassName = dependencyClassName;
        this.dependencyType = dependencyType;
        this.dependencyScore = dependencyFeatureType.getScore(config);
        this.dependencyFeatureType = dependencyFeatureType;
        this.dependencyFeatureName = dependencyFeatureName;
    }

    public String getCurrentClassName() {
        return currentClassName;
    }
    public String getDependencyClassName() {
        return dependencyClassName;
    }
    public String getDependencyType() {return dependencyType;}
    public Double getDependencyScore() {
        return dependencyScore;
    }
    public DependencyType getDependencyFeatureType() {
        return dependencyFeatureType;
    }
    public String getDependencyFeatureName() {
        return dependencyFeatureName;
    }

}
