package app.proiectlicenta.dependencyProccessor;

import app.proiectlicenta.configs.objects.Config;
import app.proiectlicenta.output.DependencyOutputter;
import app.proiectlicenta.output.enums.DependencyType;
import app.proiectlicenta.output.enums.OutputDependencyType;
import app.proiectlicenta.output.objects.DependencyOutput;
import com.jeantessier.dependency.Node;
import com.jeantessier.dependency.ClassNode;
import com.jeantessier.dependency.FeatureNode;
import com.jeantessier.dependency.PackageNode;

public class DependencyProcessor extends AbstractDependencyProcessor {
    public DependencyProcessor(Config config) {
        super(config);
    }

    private boolean isConstructor(Node node){
        return node.getName().matches(".*\\.(\\w+)\\.\\1\\(.*\\)\n");
        // com.jeantessier.dependency[.DependencyEvent.DependencyEvent(java.lang.Object)] <- is constructor
    }

    private boolean isLambda(Node node){
        return node.getName().contains("lambda$");
    }

    private boolean isMethod(Node node){
        return node.getName().contains("(") && !isConstructor(node) && !isLambda(node);
    }

    private boolean isField(Node node){
        return !isMethod(node); // Not used for now , because of if tree efficiency
    }

    private DependencyType getFeatureDependencyType(Node node){
        if(isLambda(node)){
            return DependencyType.LAMBDA_EXPRESSION;
        }
        else if(isConstructor(node)){
            return DependencyType.CONSTRUCTOR_CALL;
        }
        else if(isMethod(node)){
            return DependencyType.METHOD_CALL;
        }
        else{
            return DependencyType.FIELD_ACCESS;
        }
    }

    private void processClassDependencies(ClassNode classNode,String packageName, int packageID){
        if(config.isDebug()) {
            System.out.println("Class");
            System.out.println("    " + classNode.getName());
        }
        if(!classNode.getOutboundDependencies().isEmpty()&&!config.isDiscardOutboundDependencies()){
            if(config.isDebug()) {
                System.out.println("    Class Outbound Dependencies");
            }
            for (Node node : classNode.getOutboundDependencies()) {
                if(node instanceof ClassNode) {
                    if(config.isSkipDefaultClasses()&&(node.getName().startsWith("java.") || node.getName().startsWith("javax."))) {
                        continue;
                    }
                    if(config.isDebug()) {
                        System.out.println("        ->" + node.getName());
                    }
                    dependencyOutputter.output(new DependencyOutput(config,packageID,packageName,classNode.getName(),node.getName(),"OUTBOUND", DependencyType.EXTENDS_RELATION,""), OutputDependencyType.OUTBOUND);
                }
            }
        }
        if(!classNode.getInboundDependencies().isEmpty()&&!config.isDiscardInboundDependencies()){
            if(config.isDebug()) {
                System.out.println("    Class Inbound Dependencies");
            }
            for (Node node : classNode.getInboundDependencies()) {
                if(node instanceof ClassNode) {
                    if(config.isSkipDefaultClasses()&&(node.getName().startsWith("java.") || node.getName().startsWith("javax."))) {
                        continue;
                    }
                    if(config.isDebug()) {
                        System.out.println("        <-" + node.getName());
                    }
                    dependencyOutputter.output(new DependencyOutput(config,packageID,packageName,classNode.getName(),node.getName(),"INBOUND", DependencyType.EXTENDS_RELATION,""),OutputDependencyType.INBOUND);
                }
            }
        }
    }

    private void processFeatureDependencies(ClassNode classNode,String packageName,int packageID){
        if(config.isDebug()) {
            System.out.println("Features");
        }

        for (FeatureNode featureNode : classNode.getFeatures()) {
            if(config.isSkipDefaultClasses()&&(featureNode.getName().startsWith("java.") || featureNode.getName().startsWith("javax."))) // skip java package classes
            {
                continue;
            }
            if(config.isDebug()) {
                System.out.println("    " + featureNode.getName());
            }
            if(!featureNode.getOutboundDependencies().isEmpty()&&!config.isDiscardOutboundDependencies()){
                if(config.isDebug()) {
                    System.out.println("    Feature Outbound Dependencies");
                }
                for (Node node : featureNode.getOutboundDependencies()) {
                    if(node instanceof FeatureNode) {
                        if(config.isSkipDefaultClasses()&&(node.getName().startsWith("java.") || node.getName().startsWith("javax.")))
                        {
                            continue;
                        }
                        // skip java package classes
                        if(((FeatureNode) node).getClassNode().getName().equals(classNode.getName())) {
                            dependencyOutputter.output(new DependencyOutput(config,packageID,packageName,classNode.getName(),((FeatureNode) node).getClassNode().getName(),"SELF", getFeatureDependencyType(node),featureNode.getName()),OutputDependencyType.SELF);
                            continue;
                        }
                        // skip self dependencies
                        if(config.isDebug()) {
                            System.out.println("        ->" + node.getName());
                            System.out.println("    FeatureClass: "+((FeatureNode) node).getClassNode().getName());
                        }
                        dependencyOutputter.output(new DependencyOutput(config,packageID,packageName,classNode.getName(),((FeatureNode) node).getClassNode().getName(),"OUTBOUND", getFeatureDependencyType(node),featureNode.getName()),OutputDependencyType.OUTBOUND);
                    }
                }
            }
            if(!featureNode.getInboundDependencies().isEmpty()&&!config.isDiscardInboundDependencies()){
                if(config.isDebug()) {
                    System.out.println("    Feature Outbound Dependencies");
                }
                for (Node node : featureNode.getInboundDependencies()) {
                    if(node instanceof FeatureNode) {
                        if(config.isSkipDefaultClasses()&&(node.getName().startsWith("java.") || node.getName().startsWith("javax.")))
                        {
                            continue;
                        }
                        // skip java package classes ( there should only be in outbound anyway )
                        if(((FeatureNode) node).getClassNode().getName().equals(classNode.getName())) {
                            continue;
                        }
                        // skip self dependencies
                        if(config.isDebug()) {
                            System.out.println("        ->" + node.getName());
                            System.out.println("    FeatureClass: "+((FeatureNode) node).getClassNode().getName());
                        }
                        dependencyOutputter.output(new DependencyOutput(config,packageID,packageName,classNode.getName(),((FeatureNode) node).getClassNode().getName(),"INBOUND", getFeatureDependencyType(node),featureNode.getName()),OutputDependencyType.INBOUND);
                    }
                }
            }
        }
    }

    private void processPackageDependencies(PackageNode packageNode,int packageID){
        if(config.isDebug()) {
            System.out.println("==========================================================");
            System.out.println("Package: " + packageNode.getName());
            System.out.println("    Number Of Classes: " + packageNode.getClasses().size());
            System.out.println("==========================================================");

            System.out.println("Classes");
        }

        for (ClassNode classNode : packageNode.getClasses()) {
            if(config.isSkipDefaultClasses()&&(classNode.getName().startsWith("java.") || classNode.getName().startsWith("javax."))) // skip java package classes
            {
                continue;
            }
            processClassDependencies(classNode,packageNode.getName(),packageID);

            processFeatureDependencies(classNode,packageNode.getName(),packageID);
        }

        if(config.isDebug()) {
            System.out.println("\n");
        }
    }

    @Override
    public void processDependencies(String inputFileName, DependencyOutputter dependencyOutputter)
    {
        try {
            initializeDependencyProcessor(inputFileName, dependencyOutputter);
            int packageCounter = 0;
            int processedPackageCounter = 0;
            for (PackageNode packageNode : mainNodeFactory.getPackages().values()) {
                packageCounter++;
                if (config.getMaxNumberOfPackages() > 0 && packageCounter > config.getMaxNumberOfDependencies()) {
                    break;
                }
                if(config.isSkipDefaultClasses()&&(packageNode.getName().startsWith("java.")||packageNode.getName().startsWith("javax."))) {
                    continue; // Skip default java & javafx packages
                }
                processPackageDependencies(packageNode,processedPackageCounter);
                processedPackageCounter++;
            }
            System.out.println("Number of packages: "  + packageCounter);
            System.out.println("Number of processed packages: "  + processedPackageCounter);
            deinitializeDependencyProcessor();
        }
        catch (Exception e) {
            System.err.println("Error while processing dependencies: " + e.getMessage());
        }
    }
}
