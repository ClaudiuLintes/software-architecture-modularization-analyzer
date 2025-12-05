package app.proiectlicenta.dependencyProccessor.javaLanguage.output.enums;

public enum FeatureType {
    LAMBDA_EXPRESSION(2),
    FIELD_ACCESS(2),
    METHOD_CALL(3),
    CONSTRUCTOR_CALL(5),
    EXTENDS_RELATION(10);

    private final int score;

    FeatureType(int score) {
        this.score = score;
    }

    public int getScore() {
        return score;
    }
}

