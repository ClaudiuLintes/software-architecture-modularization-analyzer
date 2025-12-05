package app.proiectlicenta;

import app.proiectlicenta.dependencyProccessor.javaLanguage.DependencyProcessor;
import app.proiectlicenta.dependencyProccessor.javaLanguage.output.DependencyOutputter;
import app.proiectlicenta.dependencyProccessor.javaLanguage.output.DependencyOutputterCSV;
import com.jeantessier.classreader.*;
import com.jeantessier.dependency.*;

import java.util.ArrayList;
import java.util.List;

public class Main {


    public static void main(String[] args) {
        boolean SkipDefaultClasses = true;

        DependencyOutputter dependencyOutputter = new DependencyOutputterCSV();

        DependencyProcessor dependencyProcessor = new DependencyProcessor();
        //dependencyProcessor.processDependencies("dependency-finder.jar",dependencyOutputter);
        dependencyProcessor.processDependencies("FileCompresserBenchmark.jar",dependencyOutputter);
        //dependencyProcessor.processDependencies("dependency-finder.jar",dependencyOutputter);



        // Feature to Feature ( How many methods are used , what methods , method analysis)
    }
}