package app.proiectlicenta.dependencyProccessor.javaLanguage.output.objects;

import app.proiectlicenta.dependencyProccessor.javaLanguage.output.enums.DependencyType;

public class DependencyOutput {
    private final String currentClassName;
    private final String outboundClassName;
    private final Integer outboundDependencyScore;
    private final DependencyType outboundDependencyType;
    private final String outboundFeatureName;

    public DependencyOutput(String currentClassName, String outboundClassName, DependencyType outboundDependencyType, String outboundFeatureName) {
        this.currentClassName = currentClassName;
        this.outboundClassName = outboundClassName;
        this.outboundDependencyScore = outboundDependencyType.getScore();
        this.outboundDependencyType = outboundDependencyType;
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
    public DependencyType getOutboundFeatureType() {
        return outboundDependencyType;
    }
    public String getOutboundFeatureName() {
        return outboundFeatureName;
    }

}
