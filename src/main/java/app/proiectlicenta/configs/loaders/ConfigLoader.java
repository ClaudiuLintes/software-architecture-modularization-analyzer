package app.proiectlicenta.configs.loaders;

import app.proiectlicenta.configs.objects.Config;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.InputStream;

public class ConfigLoader {
    private static final String DEFAULT_CONFIG_PATH = "configs/java/defaults/dependencyOutputterDefaultConfig.json";
    private static final ObjectMapper objectMapper = new ObjectMapper();

    private static Config getHardcodedFallbackConfig()
    {
        Config config = new Config();
        config.setDebug(false);
        config.setSkipDefaultClasses(true);
        config.setDiscardSelfDependencies(false);
        config.setDiscardInboundDependencies(false);
        config.setDiscardOutboundDependencies(false);
        config.setScoreDependencies(false);
        config.setOutputGroupMode(true);
        config.setMaxNumberOfDependencies(-1);
        config.setMaxNumberOfPackages(-1);
        config.setRunID(0);
        config.setDatabaseBatchSize(2000);
        config.setDatabasePath("src/main/resources/database/storage.db");
        return config;
    }

    public static Config getConfig(String configFilePath)
    {
        try(InputStream inputStream = ConfigLoader.class.getClassLoader().getResourceAsStream(configFilePath)) {
            if (inputStream != null) {
                System.out.println("Using config file: " + configFilePath);
                return objectMapper.readValue(inputStream, Config.class);
                }
            }
        catch (Exception e) {
                System.err.println("Failed to load current config, falling back to default config.");
            }

        try (InputStream inputStream = ConfigLoader.class.getClassLoader().getResourceAsStream(DEFAULT_CONFIG_PATH)) {
            if (inputStream != null) {
                System.out.println("Using default config file: " + DEFAULT_CONFIG_PATH);
                return objectMapper.readValue(inputStream, Config.class);
            }
        }
        catch (Exception e) {
            System.err.println("Failed to load default config, falling back...");
        }

        return getHardcodedFallbackConfig();
    }
}
