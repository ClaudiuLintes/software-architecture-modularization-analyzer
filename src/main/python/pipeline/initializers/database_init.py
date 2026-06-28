import sqlite3

from utils.paths import DATABASE_PATH

TABLES_SCHEMAS = {
    "pipeline_runs": """
        run_id INTEGER,
        input_file TEXT NOT NULL,
        has_extracted_data BOOLEAN NOT NULL DEFAULT FALSE,
        status TEXT NOT NULL,
        date_ran TEXT DEFAULT (datetime('now', 'localtime')) NOT NULL,
        parameters_json TEXT NOT NULL,
        
        PRIMARY KEY(run_id),
        CONSTRAINT check_status CHECK(status IN ('PENDING', 'IN_PROGRESS', 'COMPLETED', 'FAILED'))
    """,
    "extracted_dependencies": """
        dependency_id INTEGER,
        run_id INTEGER NOT NULL,
        origin_run_id INTEGER,
        default_cluster_id INTEGER NOT NULL,
        current_package_name TEXT NOT NULL,
        current_class_name TEXT NOT NULL,
        dependency_class_name TEXT NOT NULL,
        dependency_feature_name TEXT,
        dependency_type TEXT NOT NULL,
        dependency_feature_type TEXT NOT NULL,
        dependency_score REAL,
        
        PRIMARY KEY(dependency_id),
        FOREIGN KEY(run_id) REFERENCES pipeline_runs(run_id) ON DELETE CASCADE,
        CONSTRAINT check_dependency_type CHECK(dependency_type IN ('INBOUND', 'OUTBOUND', 'SELF')),
        CONSTRAINT check_dependency_feature_type CHECK(dependency_feature_type IN ('LAMBDA_EXPRESSION', 'FIELD_ACCESS', 'METHOD_CALL', 'CONSTRUCTOR_CALL', 'EXTENDS_RELATION'))
    """,
    "cleaned_dependencies": """
        cleaned_dependency_id INTEGER,
        dependency_id INTEGER NOT NULL,
        run_id INTEGER NOT NULL,
        origin_run_id INTEGER,
        default_cluster_id INTEGER NOT NULL,
        current_package_name TEXT NOT NULL,
        current_class_name TEXT NOT NULL,
        dependency_class_name TEXT NOT NULL,
        dependency_feature_name TEXT,
        dependency_type TEXT NOT NULL,
        dependency_feature_type TEXT NOT NULL,
        dependency_score REAL,
        
        PRIMARY KEY(cleaned_dependency_id),
        FOREIGN KEY(run_id) REFERENCES pipeline_runs(run_id) ON DELETE CASCADE,
        CONSTRAINT check_dependency_type CHECK(dependency_type IN ('INBOUND', 'OUTBOUND', 'SELF')),
        CONSTRAINT check_dependency_feature_type CHECK(dependency_feature_type IN ('LAMBDA_EXPRESSION', 'FIELD_ACCESS', 'METHOD_CALL', 'CONSTRUCTOR_CALL', 'EXTENDS_RELATION'))
    """,
    "class_scoring": """
        scoring_id INTEGER,
        run_id INTEGER NOT NULL,
        origin_run_id INTEGER,
        current_class_name TEXT NOT NULL,
        importance_score REAL,
        complexity_score REAL,
        selfcomplexity_score REAL,
        total_class_score REAL,
        
        PRIMARY KEY(scoring_id),
        FOREIGN KEY(run_id) REFERENCES pipeline_runs(run_id) ON DELETE CASCADE
    """,
    "graphed_dependencies": """
        graphed_dependency_id INTEGER,
        run_id INTEGER NOT NULL,
        origin_run_id INTEGER,
        default_cluster_id INTEGER NOT NULL,
        current_package_name TEXT NOT NULL,
        current_class_name TEXT NOT NULL,
        dependency_class_name TEXT NOT NULL,
        total_score REAL,
        unique_methods_score REAL,
        final_score REAL,
        
        PRIMARY KEY(graphed_dependency_id),
        FOREIGN KEY(run_id) REFERENCES pipeline_runs(run_id) ON DELETE CASCADE
    """,
    "graph_split_dependencies": """
        split_dependency_id INTEGER,
        origin_run_id INTEGER,
        run_id INTEGER NOT NULL,
        split_status TEXT NOT NULL,
        default_cluster_id INTEGER NOT NULL,
        current_package_name TEXT NOT NULL,
        current_class_name TEXT NOT NULL,
        dependency_class_name TEXT NOT NULL,
        total_score REAL,
        unique_methods_score REAL,
        final_score REAL,
        
        PRIMARY KEY(split_dependency_id),
        FOREIGN KEY(run_id) REFERENCES pipeline_runs(run_id) ON DELETE CASCADE,
        CONSTRAINT check_split_status CHECK(split_status IN ('APPROVED', 'REJECTED', 'ERROR', 'PENDING'))
    """,
    "clustered_dependencies": """
        clustered_dependency_id INTEGER,
        run_id INTEGER NOT NULL,
        origin_run_id INTEGER,
        seed INTEGER ,
        cluster_algorithm TEXT NOT NULL,
        cluster_graph_mode TEXT NOT NULL,
        class_name TEXT NOT NULL,
        cluster_id INTEGER NOT NULL,
        
        PRIMARY KEY(clustered_dependency_id),
        FOREIGN KEY(run_id) REFERENCES pipeline_runs(run_id) ON DELETE CASCADE,
        CONSTRAINT check_cluster_algorithm CHECK(cluster_algorithm IN ('Default-Cluster','NetworkX-Louvain', 'IGraph-Leiden', 'SKNetwork-Louvain', 'SKNetwork-Leiden')),
        CONSTRAINT check_cluster_graph_mode CHECK(cluster_graph_mode IN ('DEFAULT','FULL','SPLIT'))
    """,
    "modularity_scores": """
        modularity_id INTEGER,
        run_id INTEGER NOT NULL,
        origin_run_id INTEGER,
        seed INTEGER ,
        cluster_algorithm TEXT NOT NULL,
        cluster_graph_mode TEXT NOT NULL,
        modularity_score REAL,
        algorithm_modularity_score REAL DEFAULT 0.0,
        without_manual_clustering_modularity_score REAL DEFAULT 0.0,
        
        PRIMARY KEY(modularity_id),
        FOREIGN KEY(run_id) REFERENCES pipeline_runs(run_id) ON DELETE CASCADE
        CONSTRAINT check_cluster_algorithm CHECK(cluster_algorithm IN ('Default-Cluster','NetworkX-Louvain', 'IGraph-Leiden', 'SKNetwork-Louvain', 'SKNetwork-Leiden')),
        CONSTRAINT check_cluster_graph_mode CHECK(cluster_graph_mode IN ('DEFAULT','FULL','SPLIT'))
    """,
}


def initialize_database():
    connection = sqlite3.connect(DATABASE_PATH, timeout=60)
    connection.execute("PRAGMA journal_mode=WAL;")
    connection.execute("PRAGMA foreign_keys=ON;")
    cursor = connection.cursor()

    for table_name, schema in TABLES_SCHEMAS.items():
        create_table_query = f"CREATE TABLE IF NOT EXISTS {table_name} ({schema})"
        cursor.execute(create_table_query)

    connection.commit()
    connection.close()
    print("Database initialized successfully.")


def drop_pipeline_tables():

    connection = sqlite3.connect(DATABASE_PATH, timeout=60)
    cursor = connection.cursor()

    for table_name in TABLES_SCHEMAS.keys():
        create_table_query = f"DROP TABLE IF EXISTS {table_name}"
        cursor.execute(create_table_query)

    connection.commit()
    connection.close()
    print("Database Pipeline tables dropped succesfully successfully.")
