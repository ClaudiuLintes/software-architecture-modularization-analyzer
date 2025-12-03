package app.proiectlicenta.dependencyProccessor.javaLanguage.output.objects;

import app.proiectlicenta.dependencyProccessor.javaLanguage.output.enums.FeatureType;

public class DependencyOutput {
    private final String currentClassName;
    private final String outboundClassName;
    private Integer outboundDependencyScore;
    private final FeatureType outboundFeatureType;
    private final String outboundFeatureName;

    public DependencyOutput(String currentClassName, String outboundClassName, FeatureType outboundFeatureType,  String outboundFeatureName) {
        this.currentClassName = currentClassName;
        this.outboundClassName = outboundClassName;
        this.outboundDependencyScore = 1;
        this.outboundFeatureType = outboundFeatureType;
        this.outboundFeatureName = outboundFeatureName;
    }

    public String getCurrentClassName() {
        return currentClassName;
    }
    public String getOutboundClassName() {
        return outboundClassName;
    }
    public Integer getOutboundDependencyScore() {
        return outboundDependencyScore;
    }
    public void setOutboundDependencyScore(Integer outboundDependencyScore) {
        this.outboundDependencyScore = outboundDependencyScore;
    }
    public FeatureType getOutboundFeatureType() {
        return outboundFeatureType;
    }
    public String getOutboundFeatureName() {
        return outboundFeatureName;
    }

}
