package app.proiectlicenta;

import app.proiectlicenta.configs.loaders.ConfigLoader;
import app.proiectlicenta.configs.objects.Config;
import app.proiectlicenta.dependencyProccessor.DependencyProcessor;
import app.proiectlicenta.output.DependencyOutputter;
import app.proiectlicenta.output.DependencyOutputterCSV;
import app.proiectlicenta.output.DependencyOutputterSQLite;

public class Main {


    public static void main(String[] args) {
        String configFilePath = "configs/java/dependencyOutputterConfig.json";
        String inputFilePath = "JavaDependencyExtractor-1.0-all.jar";
        String runID="999999";

        if (args.length >=1 ) {
            inputFilePath = args[0];
        }

        if (args.length>=2){
            runID=args[1];
        }

        if (args.length >=3) {
            configFilePath = args[2];
        }

        if (!configFilePath.endsWith(".json")) {
            System.err.println("Invalid config file format provided ["+configFilePath+"]");
        }

        if (!inputFilePath.endsWith(".jar")) {
            System.err.println("Invalid input file format provided [" + inputFilePath + "]");
            return;
        }

        Config config = ConfigLoader.getConfig(configFilePath);
        config.setRunID(Long.parseLong(runID));

        //DependencyOutputter dependencyOutputter = new DependencyOutputterSQLite(config);
        DependencyOutputterCSV dependencyOutputter = new DependencyOutputterCSV(config);

        DependencyProcessor dependencyProcessor = new DependencyProcessor(config);
        dependencyProcessor.processDependencies(inputFilePath,dependencyOutputter);
    }
}