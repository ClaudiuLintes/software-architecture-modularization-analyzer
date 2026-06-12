package app.proiectlicenta.configs.objects;

public class Config {
    private boolean debug;
    private boolean skipDefaultClasses;
    private boolean discardSelfDependencies;
    private boolean discardInboundDependencies;
    private boolean discardOutboundDependencies;
    private boolean scoreDependencies;
    private boolean outputGroupMode;
    private int maxNumberOfPackages;
    private int maxNumberOfDependencies;
    private long runID;
    private int databaseBatchSize;
    private String databasePath;

    // Setters

    public void setDebug(boolean debug) {
        this.debug = debug;
    }

    public void setSkipDefaultClasses(boolean skipDefaultClasses) {
        this.skipDefaultClasses = skipDefaultClasses;
    }

    public void setDiscardSelfDependencies(boolean discardSelfDependencies) {
        this.discardSelfDependencies = discardSelfDependencies;
    }

    public void setDiscardInboundDependencies(boolean discardInboundDependencies) {
        this.discardInboundDependencies = discardInboundDependencies;
    }

    public void setDiscardOutboundDependencies(boolean discardOutboundDependencies) {
        this.discardOutboundDependencies = discardOutboundDependencies;
    }

    public void setScoreDependencies(boolean scoreDependencies) {
        this.scoreDependencies = scoreDependencies;
    }

    public void setMaxNumberOfPackages(int maxNumberOfPackages) {
        this.maxNumberOfPackages = maxNumberOfPackages;
    }

    public void setMaxNumberOfDependencies(int maxNumberOfDependencies) {
        this.maxNumberOfDependencies = maxNumberOfDependencies;
    }

    public void setOutputGroupMode(boolean outputGroupMode) {
        this.outputGroupMode = outputGroupMode;
    }

    public void setRunID(long runID) {
        this.runID = runID;
    }

    public void setDatabaseBatchSize(int databaseBatchSize) {
        this.databaseBatchSize = databaseBatchSize;
    }

    public void setDatabasePath(String databasePath) {
        this.databasePath = databasePath;
    }

    // Is

    public boolean isDebug() {
        return debug;
    }

    public boolean isSkipDefaultClasses() {
        return skipDefaultClasses;
    }

    public boolean isDiscardSelfDependencies() {
        return discardSelfDependencies;
    }

    public boolean isDiscardInboundDependencies() {
        return discardInboundDependencies;
    }

    public boolean isDiscardOutboundDependencies() {
        return discardOutboundDependencies;
    }

    public boolean isScoreDependencies() {
        return scoreDependencies;
    }

    public boolean isOutputGroupMode() {
        return outputGroupMode;
    }

    // Getters

    public int getMaxNumberOfPackages() {
        return maxNumberOfPackages;
    }

    public int getMaxNumberOfDependencies() {
        return maxNumberOfDependencies;
    }

    public long getRunID() {return this.runID;}

    public int getDatabaseBatchSize() {return databaseBatchSize;}

    public String getDatabasePath() {return databasePath;}

}
