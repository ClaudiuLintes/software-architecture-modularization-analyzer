package org.example;

import com.jeantessier.classreader.*;
import com.jeantessier.dependency.*;
import com.jeantessier.dependencyfinder.ant.DependencyExtractor;

import java.util.ArrayList;
import java.util.List;

public class Main {
    private static void readAndPrintAllClasses()
    {
        try {
            NodeFactory nodeFactory = new NodeFactory();

            List<String> fileNames = new ArrayList<String>();
            fileNames.add("dependency-finder.jar");

            AggregatingClassfileLoader aggregatingClassfileLoader = new AggregatingClassfileLoader();

            aggregatingClassfileLoader.load(fileNames);

            for (Classfile classFile : aggregatingClassfileLoader.getAllClassfiles()) {
                System.out.println("-" + classFile.getClassName());
            }
        }
        catch (Exception e) {
            e.printStackTrace();
        }
    }

    private static List<ClassNode> getAllClasses(List<PackageNode> packageNodes)
    {
        List<ClassNode> allClassNodes = new ArrayList<>();
        for (PackageNode packageNode : packageNodes) {
            allClassNodes.addAll(packageNode.getClasses());
        }
        return allClassNodes;
    }

    private static void createDependencyGraph(boolean SkipDefaultClasses)
    {
        try {
            NodeFactory nodeFactory = new NodeFactory();

            List<String> fileNames = new ArrayList<String>();
            fileNames.add("dependency-finder.jar");

            CodeDependencyCollector codeDependencyCollector = new CodeDependencyCollector(nodeFactory);

            AggregatingClassfileLoader aggregatingClassfileLoader = new AggregatingClassfileLoader();

            aggregatingClassfileLoader.addLoadListener(new LoadListenerVisitorAdapter(codeDependencyCollector));

            aggregatingClassfileLoader.load(fileNames);
            int maxNumberOfPackages = 2;
            int packageCounter = 0;
            for (PackageNode packageNode : nodeFactory.getPackages().values()) {
                packageCounter++;
                if (packageCounter > maxNumberOfPackages) {
                    break;
                }
                if(SkipDefaultClasses&&(packageNode.getName().startsWith("java.")||packageNode.getName().startsWith("javax."))) {
                    continue; // Skip default java & javafx packages
                }
                System.out.println("==========================================================");
                System.out.println("Package: " + packageNode.getName());
                System.out.println("    Number Of Classes: " + packageNode.getClasses().size());
                System.out.println("    Number Of Outbound Dependencies: " + packageNode.getOutboundDependencies().size());
                System.out.println("    Number Of Inbound Dependencies: " + packageNode.getInboundDependencies().size());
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

    public static void main(String[] args) {
        boolean SkipDefaultClasses = true;

        //readAndPrintAllClasses();
        createDependencyGraph(SkipDefaultClasses);
        // Feature to Feature ( How many methods are used , what methods , method analysis)
    }
}