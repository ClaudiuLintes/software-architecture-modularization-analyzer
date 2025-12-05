package app.proiectlicenta.dependencyProccessor.javaLanguage.output.enums;

public enum DependencyType {
    LAMBDA_EXPRESSION(2),
    FIELD_ACCESS(2),
    METHOD_CALL(3),
    CONSTRUCTOR_CALL(5),
    EXTENDS_RELATION(10);

    private final int score;

    DependencyType(int score) {
        this.score = score;
    }

    public int getScore() {
        return score;
    }
}

