package app.proiectlicenta.dependencyProccessor.javaLanguage;

import app.proiectlicenta.configs.javaLanguage.loaders.ConfigLoaderDependencyOutputterCSV;
import app.proiectlicenta.configs.javaLanguage.objects.ConfigDependencyOutputterCSV;
import app.proiectlicenta.dependencyProccessor.javaLanguage.output.DependencyOutputter;
import com.jeantessier.classreader.AggregatingClassfileLoader;
import com.jeantessier.classreader.LoadListenerVisitorAdapter;
import com.jeantessier.dependency.CodeDependencyCollector;
import com.jeantessier.dependency.NodeFactory;

import java.util.List;

public abstract class AbstractDependencyProcessor {
    protected ConfigDependencyOutputterCSV config;
    protected NodeFactory mainNodeFactory;
    protected DependencyOutputter dependencyOutputter;

    private void initializeConfig()
    {
        config = ConfigLoaderDependencyOutputterCSV.getConfig();
    }

    private void initializeDependencyNodeFactory(List<String> inputFilesNames)
    {
        NodeFactory nodeFactory = new NodeFactory();

        CodeDependencyCollector codeDependencyCollector = new CodeDependencyCollector(nodeFactory);

        AggregatingClassfileLoader aggregatingClassfileLoader = new AggregatingClassfileLoader();

        aggregatingClassfileLoader.addLoadListener(new LoadListenerVisitorAdapter(codeDependencyCollector));

        aggregatingClassfileLoader.load(inputFilesNames);

        mainNodeFactory = nodeFactory;
    }

    protected void initializeDependencyProcessor(String inputFilesName, DependencyOutputter dependencyOutputter)
    {
        initializeConfig();
        initializeDependencyNodeFactory(List.of(inputFilesName));
        this.dependencyOutputter = dependencyOutputter;
        dependencyOutputter.initialize(inputFilesName);
    }

    protected void deinitializeDependencyProcessor()
    {
        dependencyOutputter.deinitialize();
    }

    public void processDependencies(String inputFilesNames, DependencyOutputter dependencyOutputter)
    {
        initializeDependencyProcessor(inputFilesNames, dependencyOutputter);
    }
}
