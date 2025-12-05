package app.proiectlicenta.configs.javaLanguage.loaders;

import app.proiectlicenta.configs.javaLanguage.objects.ConfigDependencyOutputterCSV;

public class ConfigLoaderDependencyOutputterCSV {
    private static ConfigDependencyOutputterCSV getDefaultConfig()
    {
        ConfigDependencyOutputterCSV config = new ConfigDependencyOutputterCSV();
        config.setSkipDefaultClasses(true);
        config.setDiscardSelfDependencies(true);
        config.setMaxNumberOfDependencies(-1);
        config.setMaxNumberOfPackages(-1);
        return config;
    }
    public static ConfigDependencyOutputterCSV getConfig()
    {
        return getDefaultConfig();
    }
}
