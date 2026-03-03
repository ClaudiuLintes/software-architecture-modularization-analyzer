package app.proiectlicenta.dependencyProccessor.javaLanguage.output.enums;

public enum DependencyType {
    LAMBDA_EXPRESSION(2.0),
    FIELD_ACCESS(2.0),
    METHOD_CALL(3.0),
    CONSTRUCTOR_CALL(5.0),
    EXTENDS_RELATION(10.0);

    private final double score;

    DependencyType(double score) {
        this.score = score;
    }

    public double getScore() {
        return score;
    }
}

