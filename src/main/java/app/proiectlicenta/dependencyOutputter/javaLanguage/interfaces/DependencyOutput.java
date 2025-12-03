package app.proiectlicenta.dependencyOutputter.javaLanguage.interfaces;

import app.proiectlicenta.dependencyOutputter.javaLanguage.enums.FeatureType;

public interface DependencyOutput {
    void outputToCSV(String currentClassName, String outboundClassName, String outboundDependencyScore, FeatureType outboundFeatureType, String outboundFeatureName);
}
