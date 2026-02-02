package app.proiectlicenta.dependencyProccessor.javaLanguage.output;

import app.proiectlicenta.dependencyProccessor.javaLanguage.output.objects.DependencyOutput;

import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.file.StandardOpenOption;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.Files;

public class DependencyOutputterCSV implements DependencyOutputter {

    boolean DEBUG_ENABLED = false;

    BufferedWriter bufferedWriter;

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
            System.err.println("Error creating output directory: "+ e.getMessage());
        }
    }

    private void initializeBufferedWriter(String sourceFileName) throws IOException {
        Path outputPath = Paths.get("OutputFiles", "CSV", createFileNameFromSourceName(sourceFileName));
        createOutputDirectory(outputPath.subpath(0, outputPath.getNameCount()-1));
        bufferedWriter = Files.newBufferedWriter(outputPath, StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING, StandardOpenOption.WRITE);
        if(DEBUG_ENABLED){
            System.out.println("New bufferedWriter for: "+ outputPath.toString());
        }
    }

    private void writeHeader() throws IOException {
        bufferedWriter.write("CurrentClassName,OutboundClassName,OutboundDependencyScore,OutboundDependencyType,OutboundFeatureName\n");
        if(DEBUG_ENABLED) {
            System.out.println("Outputted Header");
        }
    }

    public void initialize(String sourceFilePath)
    {
        try {
            initializeBufferedWriter(sourceFilePath);
            writeHeader();
        }
        catch (IOException e)
        {
            System.err.println("Error while initializing the CSV File: "+ e.getMessage());
            }
    }

    public void deinitialize()
    {
        try {
            bufferedWriter.close();
        }
        catch (IOException e) {
            System.err.println("Error while closing the CSV File: "+ e.getMessage());
        }
    }

    private String getOutputString(DependencyOutput dependencyOutput){
        String result = "";

        result += dependencyOutput.getCurrentClassName().replace(",","") + ",";
        result += dependencyOutput.getOutboundClassName().replace(",","") + ",";
        result += dependencyOutput.getOutboundDependencyScore().toString().replace(",","") + ",";
        result += dependencyOutput.getOutboundFeatureType().name().replace(",","") + ",";
        result += dependencyOutput.getOutboundFeatureName().replace(",","") + "\n";

        return result;
    }

    public void outputToCSV(DependencyOutput dependencyOutput) {
        try {
            if(DEBUG_ENABLED) {
                System.out.println("Outputted: " + getOutputString(dependencyOutput));
            }
            bufferedWriter.write(getOutputString(dependencyOutput));
        }
        catch (IOException e) {
            System.err.println("Error writing to CSV: "+e.getMessage());
        }
    }

}
