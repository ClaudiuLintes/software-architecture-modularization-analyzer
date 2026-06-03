package app.proiectlicenta.configs.javaLanguage.loaders;

import app.proiectlicenta.configs.javaLanguage.objects.ConfigDependencyOutputterCSV;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.File;
import java.io.InputStream;

public class ConfigLoaderDependencyOutputterCSV {
    private static final String CURRENT_CONFIG_PATH = "configs/java/dependencyOutputterConfig.json";
    private static final String DEFAULT_CONFIG_PATH = "configs/java/defaults/dependencyOutputterDefaultConfig.json";
    private static final ObjectMapper objectMapper = new ObjectMapper();

    private static ConfigDependencyOutputterCSV getHardcodedFallbackConfig()
    {
        ConfigDependencyOutputterCSV config = new ConfigDependencyOutputterCSV();
        config.setSkipDefaultClasses(true);
        config.setDiscardSelfDependencies(false);
        config.setMaxNumberOfDependencies(-1);
        config.setMaxNumberOfPackages(-1);
        return config;
    }

    public static ConfigDependencyOutputterCSV getConfig()
    {
        try(InputStream inputStream = ConfigLoaderDependencyOutputterCSV.class.getClassLoader().getResourceAsStream(CURRENT_CONFIG_PATH)) {
            if (inputStream != null) {
                System.out.println("Using config file: " + CURRENT_CONFIG_PATH);
                return objectMapper.readValue(inputStream, ConfigDependencyOutputterCSV.class);
                }
            }
        catch (Exception e) {
                System.err.println("Failed to load current config, falling back to default config.");
            }

        try (InputStream inputStream = ConfigLoaderDependencyOutputterCSV.class.getClassLoader().getResourceAsStream(DEFAULT_CONFIG_PATH)) {
            if (inputStream != null) {
                System.out.println("Using default config file: " + DEFAULT_CONFIG_PATH);
                return objectMapper.readValue(inputStream, ConfigDependencyOutputterCSV.class);
            }
        }
        catch (Exception e) {
            System.err.println("Failed to load default config, falling back...");
        }

        return getHardcodedFallbackConfig();
    }
}
