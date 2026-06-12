package app.proiectlicenta.dependencyProccessor.output.enums;

import app.proiectlicenta.configs.loaders.ConfigLoader;
import app.proiectlicenta.configs.objects.Config;

public enum DependencyType {
    LAMBDA_EXPRESSION(2.0),
    FIELD_ACCESS(2.0),
    METHOD_CALL(3.0),
    CONSTRUCTOR_CALL(5.0),
    EXTENDS_RELATION(10.0);

    private final double baseScore;

    DependencyType(double baseScore) {
        this.baseScore = baseScore;
    }

    public double getScore(Config config) {
        if (config != null && config.isScoreDependencies()) {
            return this.baseScore;
        }
        return 1.0;
    }
}

