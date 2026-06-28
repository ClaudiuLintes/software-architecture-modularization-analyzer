package app.proiectlicenta.output.objects;

import app.proiectlicenta.configs.objects.Config;
import app.proiectlicenta.output.enums.DependencyType;

public class DependencyOutput {
    private final int defaultClusterID;
    private final String currentPackageName;
    private final String currentClassName;
    private final String dependencyClassName;
    private final String dependencyType;
    private final Double dependencyScore;
    private final DependencyType dependencyFeatureType;
    private final String dependencyFeatureName;

    public DependencyOutput(Config config,int defaultClusterID,String currentPackageName,  String currentClassName, String dependencyClassName, String dependencyType, DependencyType dependencyFeatureType, String dependencyFeatureName) {
       this.defaultClusterID = defaultClusterID;
        this.currentPackageName = currentPackageName;
        this.currentClassName = currentClassName;
        this.dependencyClassName = dependencyClassName;
        this.dependencyType = dependencyType;
        this.dependencyScore = dependencyFeatureType.getScore(config);
        this.dependencyFeatureType = dependencyFeatureType;
        this.dependencyFeatureName = dependencyFeatureName;
    }

    public int getDefaultClusterID() {
        return defaultClusterID;
    }


    public String getCurrentPackageName() {
        return currentPackageName;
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
