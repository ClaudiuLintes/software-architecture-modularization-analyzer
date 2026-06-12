package app.proiectlicenta.configs.objects;

public class ConfigDependencyOutputterCSV {
    private boolean skipDefaultClasses;
    private boolean discardSelfDependencies;
    private boolean discardInboundDependencies;
    private boolean discardOutboundDependencies;
    private boolean scoreDependencies;
    private int maxNumberOfPackages;
    private int maxNumberOfDependencies;
    private boolean outputGroupMode;

    public void setSkipDefaultClasses(boolean skipDefaultClasses) {
        this.skipDefaultClasses = skipDefaultClasses;
    }

    public boolean isSkipDefaultClasses() {
        return skipDefaultClasses;
    }

    public void setDiscardSelfDependencies(boolean discardSelfDependencies) {
        this.discardSelfDependencies = discardSelfDependencies;
    }

    public boolean isDiscardSelfDependencies() {
        return discardSelfDependencies;
    }

    public boolean isDiscardInboundDependencies() { return discardInboundDependencies; }

    public boolean isDiscardOutboundDependencies() { return discardOutboundDependencies; }

    public boolean isScoreDependencies() { return scoreDependencies; }

    public boolean isOutputGroupMode() { return outputGroupMode; }

    public int getMaxNumberOfPackages() {
        return maxNumberOfPackages;
    }

    public void setMaxNumberOfPackages(int maxNumberOfPackages) {
        this.maxNumberOfPackages = maxNumberOfPackages;
    }

    public int getMaxNumberOfDependencies() {
        return maxNumberOfDependencies;
    }

    public void setMaxNumberOfDependencies(int maxNumberOfDependencies) {
        this.maxNumberOfDependencies = maxNumberOfDependencies;
    }


}
