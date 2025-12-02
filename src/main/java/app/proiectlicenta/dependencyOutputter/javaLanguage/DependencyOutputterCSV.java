package app.proiectlicenta.dependencyOutputter.javaLanguage;

import app.proiectlicenta.configs.javaLanguage.ConfigDependencyOutputterCSV;
import app.proiectlicenta.configs.javaLanguage.ConfigLoaderDependencyOutputterCSV;
import com.jeantessier.classreader.AggregatingClassfileLoader;
import com.jeantessier.classreader.LoadListenerVisitorAdapter;
import com.jeantessier.dependency.*;

import java.util.List;

public class DependencyOutputterCSV {

    private static ConfigDependencyOutputterCSV config;

    private static void initializeConfig()
    {
        config = ConfigLoaderDependencyOutputterCSV.getConfig();
    }

    private static NodeFactory initializeDependencyNodeFactory(List<String> inputFilesNames)
    {
        NodeFactory nodeFactory = new NodeFactory();

        CodeDependencyCollector codeDependencyCollector = new CodeDependencyCollector(nodeFactory);

        AggregatingClassfileLoader aggregatingClassfileLoader = new AggregatingClassfileLoader();

        aggregatingClassfileLoader.addLoadListener(new LoadListenerVisitorAdapter(codeDependencyCollector));

        aggregatingClassfileLoader.load(inputFilesNames);

        return nodeFactory;
    }

    private static void createDependencyFileCSV(boolean SkipDefaultClasses)
    {
        try {
            NodeFactory nodeFactory = initializeDependencyNodeFactory(List.of("dependency-finder.jar"));
            int packageCounter = 0;
            for (PackageNode packageNode : nodeFactory.getPackages().values()) {
                packageCounter++;
                if (config.getMaxNumberOfPackages() > 0 && packageCounter > config.getMaxNumberOfDependencies()) {
                    break;
                }
                if(SkipDefaultClasses&&(packageNode.getName().startsWith("java.")||packageNode.getName().startsWith("javax."))) {
                    continue; // Skip default java & javafx packages
                }
                System.out.println("==========================================================");
                System.out.println("Package: " + packageNode.getName());
                System.out.println("    Number Of Classes: " + packageNode.getClasses().size());
                System.out.println("==========================================================");

                System.out.println("Classes");

                for (ClassNode classNode : packageNode.getClasses()) {
                    if(SkipDefaultClasses&&(classNode.getName().startsWith("java.") || classNode.getName().startsWith("javax."))) // skip java package classes
                    {
                        continue;
                    }
                    System.out.println("    " + classNode.getName()+ "  vs  " + classNode.getSimpleName());


                    if(!classNode.getOutboundDependencies().isEmpty()){
                        System.out.println("    Class Outbound Dependencies");
                        for (Node node : classNode.getOutboundDependencies()) {
                            if(node instanceof ClassNode) {
                                System.out.println("        ->" + node.getName());
                            }
                        }
                    }

                    System.out.println("Features");

                    for (FeatureNode featureNode : classNode.getFeatures()) {
                        if(SkipDefaultClasses&&(featureNode.getName().startsWith("java.") || featureNode.getName().startsWith("javax."))) // skip java package classes
                        {
                            continue;
                        }
                        System.out.println("    " + featureNode.getName());

                        if(!featureNode.getOutboundDependencies().isEmpty()){
                            System.out.println("    Feature Outbound Dependencies");
                            for (Node node : featureNode.getOutboundDependencies()) {
                                if(node instanceof FeatureNode) {
                                    if(SkipDefaultClasses&&(node.getName().startsWith("java.") || node.getName().startsWith("javax."))) // skip java package classes
                                    {
                                        continue;
                                    }
                                    System.out.println("        ->" + node.getName());
                                }
                            }
                        }
                    }
                }

                System.out.println("\n");
            }
        }
        catch (Exception e) {
            e.printStackTrace();
        }
    }
}
