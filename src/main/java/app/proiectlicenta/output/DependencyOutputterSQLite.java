package app.proiectlicenta.output;

import app.proiectlicenta.configs.objects.Config;
import app.proiectlicenta.output.enums.OutputDependencyType;
import app.proiectlicenta.output.objects.DependencyOutput;

import java.sql.*;


public class DependencyOutputterSQLite extends DependencyOutputter {
    public DependencyOutputterSQLite(Config config) {
        super(config);
    }

    private Connection connection;
    private PreparedStatement preparedStatement;
    private int currentBatchCount = 0;
    private int totalBatchCount = 0;

    public void initialize(String sourceFilePath) {
        try{

            connection = DriverManager.getConnection("jdbc:sqlite:" + config.getDatabasePath());
            connection.setAutoCommit(false);

            String command_insertSQL= "INSERT INTO extracted_dependencies (run_id,default_cluster_id,current_package_name,current_class_name,dependency_class_name,dependency_feature_name,dependency_type,dependency_feature_type,dependency_score) VALUES (?,?,?,?,?,?,?,?,?)";
            preparedStatement = connection.prepareStatement(command_insertSQL);
            System.out.println("Successfully initialized DependencyOutputterSQLite");

        }
        catch (SQLException e){
            System.err.println("Error Message: " + e.getMessage());
        }
    }

    private void writeBatch() throws SQLException {
        if(currentBatchCount>0){
            preparedStatement.executeBatch();
            connection.commit();
            totalBatchCount=totalBatchCount+currentBatchCount;
            currentBatchCount=0;
        }
    }

    public void deinitialize(){
        try{
            writeBatch();
            preparedStatement.close();
            connection.close();
            System.out.println("Successfully added to database "+ totalBatchCount +" entries");
        }
        catch (SQLException e){
            System.err.println("Error Message: " + e.getMessage());
        }
    }


    public void output(DependencyOutput dependencyOutput, OutputDependencyType outputDependencyType)
    {
        try {
            preparedStatement.setLong(1, config.getRunID());
            preparedStatement.setInt(2, dependencyOutput.getDefaultClusterID());
            preparedStatement.setString(3, dependencyOutput.getCurrentPackageName());
            preparedStatement.setString(4, dependencyOutput.getCurrentClassName().replace(",", ""));
            preparedStatement.setString(5, dependencyOutput.getDependencyClassName().replace(",", ""));

            if (dependencyOutput.getDependencyFeatureName() == null) {
                preparedStatement.setNull(6, java.sql.Types.VARCHAR);
            }
            else {
                preparedStatement.setString(6, dependencyOutput.getDependencyFeatureName().replace(",", ""));
            }

            preparedStatement.setString(7, dependencyOutput.getDependencyType().replace(",", ""));
            preparedStatement.setString(8, dependencyOutput.getDependencyFeatureType().name().replace(",", ""));
            if (dependencyOutput.getDependencyScore() == null) {
                preparedStatement.setNull(9, java.sql.Types.REAL);
            } else {
                preparedStatement.setDouble(9, dependencyOutput.getDependencyScore());
            }

            preparedStatement.addBatch();
            currentBatchCount++;

            if (currentBatchCount >= config.getDatabaseBatchSize())
            {
                writeBatch();
            }
        }
        catch (SQLException e){
            System.err.println("Error Message: " + e.getMessage());
        }

    }
}
