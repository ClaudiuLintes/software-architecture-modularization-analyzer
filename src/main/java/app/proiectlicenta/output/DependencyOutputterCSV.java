package app.proiectlicenta.dependencyProccessor.output;

import app.proiectlicenta.configs.loaders.ConfigLoader;
import app.proiectlicenta.configs.objects.Config;
import app.proiectlicenta.dependencyProccessor.output.enums.OutputDependencyType;
import app.proiectlicenta.dependencyProccessor.output.objects.DependencyOutput;

import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.file.StandardOpenOption;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.Files;

public class DependencyOutputterCSV implements DependencyOutputter {

    private static long currentDependencyID = 0;

    private BufferedWriter groupBufferWriter;

    private final Config config;
    public DependencyOutputterCSV(Config config){
        this.config = config;
    }

    private class CsvFileOutputter {
        private final String filePath;
        private final String dependencyType;
        private final BufferedWriter bufferedWriter;

        public CsvFileOutputter(String filePath,String dependencyType) throws IOException {
            this.filePath = filePath;
            this.dependencyType = dependencyType;
            Path outputPath = Paths.get("OutputFiles", "CSV","ExtractedData", filePath);
            createOutputDirectory(outputPath.subpath(0, outputPath.getNameCount() - 1));
            bufferedWriter = Files.newBufferedWriter(outputPath, StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING, StandardOpenOption.WRITE);
            if (DEBUG_ENABLED) {
                System.out.println("New bufferedWriter for: " + outputPath.toString());
            }
        }

        private void writeHeader() throws IOException {
            bufferedWriter.write("CurrentClassName,"+dependencyType+"ClassName,"+dependencyType+"DependencyScore,"+dependencyType+"DependencyType,"+dependencyType+"FeatureName\n");
            if(DEBUG_ENABLED) {
                System.out.println("Outputted "+dependencyType+" Header");
            }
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

        private void closeBufferedWriter()
        {
            try {
                bufferedWriter.close();
            } catch (IOException e) {
                System.err.println("Error closing "+dependencyType+"BufferedWriter: "+ e.getMessage());
            }
        }
    }

    private CsvFileOutputter selfDependencyCSVOutputter;
    private CsvFileOutputter inboundDependencyCSVOutputter;
    private CsvFileOutputter outboundDependencyCSVOutputter;

    private final boolean DEBUG_ENABLED = false;

    private String createFileNameFromSourceName(String fileName,String fileSubname)throws IOException{
        String newFilePath = "";
        if(fileName.endsWith(".jar")){
            newFilePath = fileName.substring(0, fileName.lastIndexOf("."));
            newFilePath = newFilePath+fileSubname+".csv";
        }
        else
        {
            throw new IOException("Unrecognized file type");
        }
        return newFilePath;
    }

    private void writeGroupHeader() throws IOException {
        groupBufferWriter.write("dependency_id,run_id,current_class_name,dependency_class_name,dependency_feature_name,dependency_type,dependency_feature_type,dependency_score\n");
    }

    private void writeHeaders() throws IOException{
        if (config.isOutputGroupMode()){
            writeGroupHeader();
            return;
        }
        if(!config.isDiscardSelfDependencies()) {
            this.selfDependencyCSVOutputter.writeHeader();
        }
        if (!config.isDiscardInboundDependencies()) {
            this.inboundDependencyCSVOutputter.writeHeader();
        }
        if  (!config.isDiscardOutboundDependencies()) {
            this.outboundDependencyCSVOutputter.writeHeader();
        }
    }

    private void initializeCsvFileOutputters(String sourceFilePath) throws IOException {
        if (config.isOutputGroupMode()) {
            String filePath=createFileNameFromSourceName(sourceFilePath,"AllDependencies");
            Path outputPath = Paths.get("OutputFiles", "CSV","ExtractedData", filePath);
            groupBufferWriter = Files.newBufferedWriter(outputPath, StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING, StandardOpenOption.WRITE);
            return;
        }
        if(!config.isDiscardSelfDependencies()) {
            this.selfDependencyCSVOutputter = new CsvFileOutputter(createFileNameFromSourceName(sourceFilePath, "SelfDependencies"), "Self");
        }
        if (!config.isDiscardInboundDependencies()) {
            this.inboundDependencyCSVOutputter = new  CsvFileOutputter(createFileNameFromSourceName(sourceFilePath,"InboundDependencies"),"Inbound");
        }
        if  (!config.isDiscardOutboundDependencies()) {
            this.outboundDependencyCSVOutputter = new  CsvFileOutputter(createFileNameFromSourceName(sourceFilePath,"OutboundDependencies"),"Outbound");
        }
    }

    public void initialize(String sourceFilePath)
    {
        try {
            initializeCsvFileOutputters(sourceFilePath);
            writeHeaders();
        }
        catch (IOException e)
        {
            System.err.println("Error while initializing the CSV File: "+ e.getMessage());
            }
    }

    public void deinitialize()
    {
        if (config.isOutputGroupMode()) {
            try {
                groupBufferWriter.close();
            } catch (IOException e) {
                System.err.println("Error closing GroupBufferedWriter: "+ e.getMessage());
            }
            return;
        }
        if(!config.isDiscardSelfDependencies()) {
            this.selfDependencyCSVOutputter.closeBufferedWriter();
        }
        if(!config.isDiscardInboundDependencies()) {
            this.inboundDependencyCSVOutputter.closeBufferedWriter();
        }
        if  (!config.isDiscardOutboundDependencies()) {
            this.outboundDependencyCSVOutputter.closeBufferedWriter();
        }
    }

    private String getOutputString(DependencyOutput dependencyOutput){
        String result = "";

        result += dependencyOutput.getCurrentClassName().replace(",","") + ",";
        result += dependencyOutput.getDependencyClassName().replace(",","") + ",";
        result += dependencyOutput.getDependencyScore().toString().replace(",","") + ",";
        result += dependencyOutput.getDependencyFeatureType().name().replace(",","") + ",";
        result += dependencyOutput.getDependencyFeatureName().replace(",","") + "\n";

        return result;
    }

    private String getGroupOutputString(DependencyOutput dependencyOutput){
        String result = "";

        result += currentDependencyID++ + ",";
        result += config.getRunID() + ",";
        result += dependencyOutput.getCurrentClassName().replace(",","") + ",";
        result += dependencyOutput.getDependencyClassName().replace(",","") + ",";
        result += dependencyOutput.getDependencyFeatureName().replace(",","") + ",";
        result += dependencyOutput.getDependencyType().replace(",","") + ",";
        result += dependencyOutput.getDependencyFeatureType().name().replace(",","") + ",";
        result += dependencyOutput.getDependencyScore().toString().replace(",","") + "\n";

        return result;
    }

    public void outputToCSV(DependencyOutput dependencyOutput, OutputDependencyType outputDependencyType) {
        try {
            if(DEBUG_ENABLED) {
                System.out.println("Outputted: " + getOutputString(dependencyOutput));
            }
            if(config.isOutputGroupMode())
            {
                groupBufferWriter.write(getGroupOutputString(dependencyOutput));
                return;
            }
            if(outputDependencyType == OutputDependencyType.SELF) {
                selfDependencyCSVOutputter.bufferedWriter.write(getOutputString(dependencyOutput));
            }
            else if(outputDependencyType == OutputDependencyType.INBOUND) {
                inboundDependencyCSVOutputter.bufferedWriter.write(getOutputString(dependencyOutput));
            }
            else if(outputDependencyType == OutputDependencyType.OUTBOUND) {
                outboundDependencyCSVOutputter.bufferedWriter.write(getOutputString(dependencyOutput));
            }
            else
                {
                throw new IOException("Unrecognized output type");
                }
        }
        catch (IOException e) {
            System.err.println("Error writing to CSV: "+e.getMessage());
        }
    }

}
