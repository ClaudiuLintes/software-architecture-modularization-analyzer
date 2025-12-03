package app.proiectlicenta.dependencyProccessor.javaLanguage.output;

import app.proiectlicenta.dependencyProccessor.javaLanguage.output.enums.FeatureType;
import app.proiectlicenta.dependencyProccessor.javaLanguage.output.objects.DependencyOutput;

import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.file.StandardOpenOption;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.Files;

public class DependencyOutputterCSV implements DependencyOutputter {

    private HashMap<FeatureType, Integer> dependencyOutputMap;

    BufferedWriter bufferedWriter;



    private void initializeDependencyOutputMap(){
        dependencyOutputMap = new HashMap<>();
        List<Integer> scores = Arrays.asList(1,1,2,5);

        FeatureType[] features = FeatureType.values();
        for(int i = 0; i < features.length; i++){
            dependencyOutputMap.put(features[i], scores.get(i));
        }
    }

    private String createFileNameFromSourceName(String fileName){
        String newFilePath = "";
        if(fileName.endsWith(".jar")){
            newFilePath = fileName.substring(0, fileName.lastIndexOf("."));
            newFilePath = newFilePath + "ExtractedDependencies.csv";
        }
        return newFilePath;
    }

    private void createOutputDirectory(Path outputPath)
    {
        try{
            Files.createDirectories(outputPath);
        }
        catch (IOException e){
            e.printStackTrace();
        }
    }

    private void initializeBufferedWriter(String sourceFileName) throws IOException {
        Path outputPath = Paths.get("OutputFiles", "CSV", createFileNameFromSourceName(sourceFileName));
        createOutputDirectory(outputPath.subpath(0, outputPath.getNameCount()-1));
        bufferedWriter = Files.newBufferedWriter(outputPath, StandardOpenOption.CREATE);
    }

    private void writeHeader() throws IOException {
        bufferedWriter.write("CurrentClassName,OutboundClassName,OutboundFeatureScore,OutboundFeatureType,OutboundFeatureName\n");
    }

    public void initialize(String sourceFilePath)
    {
        try {
            initializeDependencyOutputMap();
            initializeBufferedWriter(sourceFilePath);
            writeHeader();
        }
        catch (IOException e)
        {
            e.printStackTrace();
            }
    }

    private String getOutputString(DependencyOutput dependencyOutput){
        dependencyOutput.setOutboundDependencyScore(dependencyOutputMap.get(dependencyOutput.getOutboundFeatureType()));

        String result = "";

        result += dependencyOutput.getCurrentClassName() + ",";
        result += dependencyOutput.getOutboundClassName() + ",";
        result += dependencyOutput.getOutboundDependencyScore().toString() + ",";
        result += dependencyOutput.getOutboundFeatureType().name() + ",";
        result += dependencyOutput.getOutboundFeatureName() + "\n";

        return result;
    }

    public void outputToCSV(DependencyOutput dependencyOutput) {
        try {
            bufferedWriter.write(getOutputString(dependencyOutput));
        }
        catch (IOException e) {
            e.printStackTrace();
        }
    }

}
