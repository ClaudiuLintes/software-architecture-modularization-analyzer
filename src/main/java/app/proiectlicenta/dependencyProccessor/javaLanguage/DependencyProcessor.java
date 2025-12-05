package app.proiectlicenta.dependencyProccessor.javaLanguage;

import app.proiectlicenta.configs.javaLanguage.objects.ConfigDependencyOutputterCSV;
import app.proiectlicenta.configs.javaLanguage.loaders.ConfigLoaderDependencyOutputterCSV;
import app.proiectlicenta.dependencyProccessor.javaLanguage.output.DependencyOutputter;
import app.proiectlicenta.dependencyProccessor.javaLanguage.output.enums.FeatureType;
import app.proiectlicenta.dependencyProccessor.javaLanguage.output.objects.DependencyOutput;
import com.jeantessier.classreader.AggregatingClassfileLoader;
import com.jeantessier.classreader.LoadListenerVisitorAdapter;
import com.jeantessier.dependency.*;

import java.util.List;

public class DependencyProcessor extends AbstractDependencyProcessor {
    private static final boolean DEBUG_ENABLED = true;
    @Override
    public void processDependencies(String inputFilesName, DependencyOutputter dependencyOutputter)
    {
        try {
            initializeDependencyProcessor(inputFilesName, dependencyOutputter);
            int packageCounter = 0;
            DependencyOutput currentDependencyOutput;
            for (PackageNode packageNode : mainNodeFactory.getPackages().values()) {
                packageCounter++;
                if (config.getMaxNumberOfPackages() > 0 && packageCounter > config.getMaxNumberOfDependencies()) {
                    break;
                }
                if(config.isSkipDefaultClasses()&&(packageNode.getName().startsWith("java.")||packageNode.getName().startsWith("javax."))) {
                    continue; // Skip default java & javafx packages
                }
                if(DEBUG_ENABLED) {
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
                    if(DEBUG_ENABLED) {
                        System.out.println("Class");
                        System.out.println("    " + classNode.getName());
                    }
                    if(!classNode.getOutboundDependencies().isEmpty()){
                        if(DEBUG_ENABLED) {
                            System.out.println("    Class Outbound Dependencies");
                        }
                        for (Node node : classNode.getOutboundDependencies()) {
                            if(node instanceof ClassNode) {
                                if(config.isSkipDefaultClasses()&&(node.getName().startsWith("java.") || node.getName().startsWith("javax."))) {
                                    continue;
                                }
                                if(DEBUG_ENABLED) {
                                System.out.println("        ->" + node.getName());
                                }
                                currentDependencyOutput = new DependencyOutput(classNode.getName(),node.getName(), FeatureType.EXTENDS_RELATION,"");
                                dependencyOutputter.outputToCSV(currentDependencyOutput);
                            }
                        }
                    }
                    if(DEBUG_ENABLED) {
                        System.out.println("Features");
                    }

                    if(!classNode.getSimpleName().equals("NodeHandler"))
                    {
                        continue;
                    }

                    for (FeatureNode featureNode : classNode.getFeatures()) {
                        if(config.isSkipDefaultClasses()&&(featureNode.getName().startsWith("java.") || featureNode.getName().startsWith("javax."))) // skip java package classes
                        {
                            continue;
                        }
                        if(DEBUG_ENABLED) {
                            System.out.println("    " + featureNode.getName());
                        }
                        if(!featureNode.getOutboundDependencies().isEmpty()){
                            if(DEBUG_ENABLED) {
                                System.out.println("    Feature Outbound Dependencies");
                            }
                            for (Node node : featureNode.getOutboundDependencies()) {
                                if(node instanceof FeatureNode) {
                                    if(config.isSkipDefaultClasses()&&(node.getName().startsWith("java.") || node.getName().startsWith("javax."))) // skip java package classes
                                    {
                                        continue;
                                    }
                                    if(DEBUG_ENABLED) {
                                        System.out.println("        ->" + node.getName());
                                    }
                                }
                            }
                        }
                    }
                }

                if(DEBUG_ENABLED) {
                    System.out.println("\n");
                }
            }
        }
        catch (Exception e) {
            e.printStackTrace();
        }
    }
}
