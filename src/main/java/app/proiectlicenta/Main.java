package app.proiectlicenta;

import app.proiectlicenta.dependencyOutputter.javaLanguage.DependencyOutputterCSV;
import com.jeantessier.classreader.*;
import com.jeantessier.dependency.*;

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

    public static void main(String[] args) {
        boolean SkipDefaultClasses = true;
        DependencyOutputterCSV.createDependencyFileCSV();
        //readAndPrintAllClasses();
        // Feature to Feature ( How many methods are used , what methods , method analysis)
    }
}