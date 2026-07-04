import sqlite3
import subprocess
import re
import os
import pandas as pd
from pathlib import Path
import datetime

from utils.paths import (
    DATABASE_PATH,
    MOJO_MAIN_PATH,
    SOURCE_MOJO_PATH,
    TARGET_MOJO_PATH,
    REFACTORING_OUTPUT_PATH,
)


def get_best_run_from_database(numberOfLastRuns, input_file: str) -> pd.DataFrame:
    connection = sqlite3.connect(DATABASE_PATH, timeout=60)
    statement = f"""
    SELECT 
        run.*, 
        ms.seed, 
        ms.cluster_algorithm, 
        ms.cluster_graph_mode, 
        ms.modularity_score 
    FROM pipeline_runs run 
    INNER JOIN modularity_scores ms ON run.run_id = ms.run_id 
    WHERE run.input_file = ? 
      AND run.run_id IN (
          SELECT run_id 
          FROM pipeline_runs 
          WHERE input_file = ? AND status = 'COMPLETED'
          ORDER BY run_id DESC 
          LIMIT ?
      )
    ORDER BY ms.modularity_score DESC
    LIMIT 1
    """
    dataframe = pd.read_sql_query(
        statement, connection, params=(input_file, input_file, numberOfLastRuns)
    )
    connection.close()
    return dataframe


def get_best_run_cluster_dataframe_from_database(
    run_id: int, input_file: str, cluster_algorithm: str, cluster_mode: str, seed: int
) -> pd.DataFrame:
    connection = sqlite3.connect(DATABASE_PATH, timeout=60)
    statement = """ 
        SELECT 
            run.*, 
            mscore.seed, 
            mscore.cluster_algorithm, 
            mscore.cluster_graph_mode, 
            mscore.modularity_score,
            cluster_map.class_name,
            cluster_map.cluster_id AS calibrated_cluster_id,
            default_map.cluster_id AS default_cluster_id
            
        FROM pipeline_runs run 
        
        INNER JOIN modularity_scores mscore 
            ON run.run_id = mscore.run_id 
            
        INNER JOIN clustered_dependencies cluster_map 
            ON run.run_id = cluster_map.run_id 
            AND mscore.seed IS cluster_map.seed
            AND mscore.cluster_algorithm = cluster_map.cluster_algorithm
            AND mscore.cluster_graph_mode = cluster_map.cluster_graph_mode
            
        INNER JOIN clustered_dependencies default_map
            ON run.run_id = default_map.run_id
            AND cluster_map.class_name = default_map.class_name
            AND default_map.cluster_algorithm = 'Default-Cluster'
            AND default_map.cluster_graph_mode = 'DEFAULT'
                
        WHERE run.run_id = ?
        AND run.input_file = ?
        AND run.status = 'COMPLETED'
        AND mscore.cluster_algorithm = ?
        AND mscore.cluster_graph_mode = ?
        AND mscore.seed = ?
        ORDER BY mscore.modularity_score DESC
    """
    dataframe = pd.read_sql_query(
        statement,
        connection,
        params=(run_id, input_file, cluster_algorithm, cluster_mode, seed),
    )
    connection.close()
    return dataframe


def get_run_default_cluster_dataframe_from_database(
    run_id: int, input_file: str
) -> pd.DataFrame:
    connection = sqlite3.connect(DATABASE_PATH, timeout=60)
    statement = f""" 
    SELECT 
        run.*, 
        mscore.cluster_algorithm, 
        mscore.cluster_graph_mode, 
        mscore.modularity_score,
        cluster_map.class_name,
        cluster_map.cluster_id,
    FROM pipeline_runs run 
    
    INNER JOIN modularity_scores mscore 
        ON run.run_id = mscore.run_id 
        
    RIGHT JOIN clustered_dependencies cluster_map 
        ON run.run_id = cluster_map.run_id 
        AND mscore.cluster_algorithm = cluster_map.cluster_algorithm
        AND mscore.cluster_graph_mode = cluster_map.cluster_graph_mode
             
    WHERE run.run_id = ?
      AND run.input_file = ?
      AND run.status = 'COMPLETED'
      AND mscore.cluster_algorithm = ?
      AND mscore.cluster_graph_mode = ?
    ORDER BY mscore.modularity_score DESC
    """
    dataframe = pd.read_sql_query(
        statement,
        connection,
        params=(run_id, input_file, "Default-Cluster", "DEFAULT"),
    )
    connection.close()
    return dataframe


def get_cluster_id_package_map_from_database(input_file) -> dict:
    connection = sqlite3.connect(DATABASE_PATH, timeout=60)
    statement = f"""
        SELECT 
            default_cluster_id,
            current_package_name
        FROM extracted_dependencies
        WHERE run_id = (
            SELECT run_id 
            FROM pipeline_runs 
            WHERE input_file = ? 
              AND has_extracted_data = 1 -- True in SQLite is represented as 1
            ORDER BY date_ran DESC 
            LIMIT 1
        )
    """
    dataframe = pd.read_sql_query(statement, connection, params=(input_file,))
    connection.close()

    dictionary = (
        dataframe.groupby("default_cluster_id")["current_package_name"]
        .agg(lambda x: x.mode()[0] if not x.mode().empty else "Unknown_Package")
        .to_dict()
    )

    return dictionary


def calculate_mojofm(
    dataframe: pd.DataFrame,
    source_column: str = "cluster_name",
    target_column: str = "package_name",
    debug: bool = False,
) -> float:

    if dataframe.empty:
        print("DataFrame is empty. Cannot calculate MojoFM.")
        return 0.0

    source_file = SOURCE_MOJO_PATH
    target_file = TARGET_MOJO_PATH

    try:
        if debug:
            print(
                "Source sample:",
                list(zip(dataframe[source_column], dataframe["class_name"]))[:2],
            )
        with open(source_file, "w") as f:
            for cluster, class_name in zip(
                dataframe[source_column], dataframe["class_name"]
            ):
                f.write(f"contain {cluster} {class_name}\n")

        if debug:
            print(
                "Target sample:",
                list(zip(dataframe[target_column], dataframe["class_name"]))[:2],
            )
        with open(target_file, "w") as f:
            for cluster, class_name in zip(
                dataframe[target_column], dataframe["class_name"]
            ):
                f.write(f"contain {cluster} {class_name}\n")

        result = subprocess.run(
            ["java", "-jar", MOJO_MAIN_PATH, SOURCE_MOJO_PATH, TARGET_MOJO_PATH, "-fm"],
            capture_output=True,
            text=True,
            check=True,
        )

        output = result.stdout.strip()
        filtered_output = re.search(r"[-+]?\d*\.\d+|\d+", output)

        if os.path.exists(source_file):
            os.remove(source_file)
        if os.path.exists(target_file):
            os.remove(target_file)

        if filtered_output:
            return float(filtered_output.group())
        else:
            print(f"No numeric output found from MojoFM.: \n {output}")
            return 0.0
    except subprocess.CalledProcessError as e:
        print(f"Error executing MojoFM: {e.stderr}")
        return 0.0
    except FileNotFoundError as e:
        print(f"File not found: {e}")
        return 0.0


def clean_database(
    numberOfRuns,
    debug: bool = False,
):
    connection = sqlite3.connect(DATABASE_PATH, timeout=60)
    with connection:

        cursor = connection.cursor()

        statement_startingRunID = """
            SELECT MIN(run_id) FROM (
                        SELECT run_id FROM pipeline_runs 
                        ORDER BY run_id DESC 
                        LIMIT ?
                    );
        """

        cursor.execute(statement_startingRunID, (numberOfRuns,))
        result = cursor.fetchone()

        if not result or result[0] is None:
            print("No pipeline runs found to delete.")
            return

        startingRunID = int(result[0])

        statements_deletion = [
            "DELETE FROM modularity_scores WHERE run_id >= ?;",
            "DELETE FROM cleaned_dependencies WHERE run_id >= ?;",
            "DELETE FROM clustered_dependencies WHERE run_id >= ?;",
            "DELETE FROM pipeline_runs WHERE run_id >= ?;",
        ]

        total_deleted_rows = 0
        for statement in statements_deletion:
            cursor.execute(statement, (startingRunID,))
            total_deleted_rows += cursor.rowcount
    if debug:
        print(
            f"Data has been cleaned by deleting the runs in [{startingRunID}-{startingRunID+numberOfRuns-1}] {total_deleted_rows} rows being affected"
        )

    connection.close()


def get_purity_index_mean(package_cluster_relation_matrix):
    cluster_purity_total = 0

    numberOfClusters = len(package_cluster_relation_matrix.columns)

    for cluster in package_cluster_relation_matrix:
        individual_classes_counts = package_cluster_relation_matrix[cluster]
        total_classes_count = individual_classes_counts.sum()

        if total_classes_count == 0:
            continue

        proportions = (
            individual_classes_counts / total_classes_count
        )  # Classes of specific package (species) [in current cluster] / All classes of all packages (species) [in current cluster]
        purity_index = (proportions**2).sum()
        cluster_purity_total = cluster_purity_total + purity_index

    cluster_purity_mean = cluster_purity_total / numberOfClusters

    return cluster_purity_mean


import pandas as pd


def generate_cluster_package_names(package_cluster_relation_matrix):
    cluster_to_package_map = {}
    merged_packages_registry = {}

    packages = package_cluster_relation_matrix.index.tolist()
    clusters = package_cluster_relation_matrix.columns.tolist()

    numberOfPackages = len(packages)
    numberOfClusters = len(clusters)

    # Extract base common root for fallback generation
    def extract_base_package_form(packageList):
        if not packageList:
            return "com.custom.generated"
        splits = [p.split(".") for p in packageList]
        minLen = min(len(s) for s in splits)
        commonParts = []
        for i in range(minLen):
            currentToken = splits[0][i]
            if all(s[i] == currentToken for s in splits):
                commonParts.append(currentToken)
            else:
                break
        return ".".join(commonParts) if commonParts else "com.custom.generated"

    base_package_root = extract_base_package_form(packages)

    used_packages = set()

    # --- SCENARIOS 1 & 2: Packages <= Clusters ---
    if numberOfPackages <= numberOfClusters:
        leaderboard = []
        for cluster in clusters:
            for package in packages:
                score = package_cluster_relation_matrix.loc[package, cluster]
                if score > 0:
                    leaderboard.append((score, cluster, package))

        leaderboard.sort(key=lambda x: x[0], reverse=True)

        for score, cluster, package in leaderboard:
            if cluster not in cluster_to_package_map and package not in used_packages:
                cluster_to_package_map[cluster] = package
                used_packages.add(package)

        for cluster in clusters:
            if cluster not in cluster_to_package_map:
                remaining_packages = [p for p in packages if p not in used_packages]
                if remaining_packages:
                    next_best_package = max(
                        remaining_packages,
                        key=lambda p: package_cluster_relation_matrix.loc[p].sum(),
                    )
                    cluster_to_package_map[cluster] = next_best_package
                    used_packages.add(next_best_package)
                else:
                    cluster_to_package_map[cluster] = (
                        f"{base_package_root}.partitioned.{cluster.lower().replace(' ', '_')}"
                    )

    # --- SCENARIO 3: Packages > Clusters ---
    else:
        for cluster in clusters:
            ranked_packages = (
                package_cluster_relation_matrix[cluster]
                .sort_values(ascending=False)
                .index.tolist()
            )

            assigned = False
            for package in ranked_packages:
                if (
                    package not in used_packages
                    and package_cluster_relation_matrix.loc[package, cluster] > 0
                ):
                    cluster_to_package_map[cluster] = package
                    used_packages.add(package)
                    assigned = True
                    break

            if not assigned:
                for package in ranked_packages:
                    if package not in used_packages:
                        cluster_to_package_map[cluster] = package
                        used_packages.add(package)
                        break

        remaining_packages = [p for p in packages if p not in used_packages]
        while remaining_packages:
            excess_package = remaining_packages.pop(0)
            best_matching_cluster = package_cluster_relation_matrix.loc[
                excess_package
            ].idxmax()

            current_assignment = cluster_to_package_map[best_matching_cluster]

            if not current_assignment.endswith(
                f".merged.{best_matching_cluster.lower().replace(' ', '_')}"
            ):
                new_merged_name = f"{base_package_root}.merged.{best_matching_cluster.lower().replace(' ', '_')}"
                merged_packages_registry[new_merged_name] = [current_assignment]
                cluster_to_package_map[best_matching_cluster] = new_merged_name

            merged_packages_registry[
                cluster_to_package_map[best_matching_cluster]
            ].append(excess_package)

    return cluster_to_package_map, merged_packages_registry


def output_refactoring_report(
    best_run_dataframe: pd.DataFrame,
    merged_packages_registry: dict,
    information_dictionary: dict,
):
    dataframe = best_run_dataframe.copy()
    input_file = str(dataframe["input_file"].iloc[0])
    output_file = Path(input_file).stem + "-refactored.txt"
    output_file_path = REFACTORING_OUTPUT_PATH / output_file

    with open(output_file_path, "w") as f:

        # System Information
        f.write("=" * 100 + "\n")
        f.write(
            f"SYSTEM REFACTORING & ARCHITECTURAL REALIGNMENT REPORT ({datetime.date.today()})\n"
        )
        f.write("=" * 100 + "\n\n")

        f.write("ENVIRONMENT & PERFORMANCE METRICS\n")
        f.write("-" * 50 + "\n")
        for key, value in information_dictionary.items():
            f.write(f"  {key:<30}: {value}\n")
        f.write("\n" + "=" * 100 + "\n\n")

        # Package blueprint & merge registry

        f.write("CONFIGURATION DOMAINS (Packages)\n")
        f.write("-" * 50 + "\n")
        f.write(
            "Below is the consolidated target package architecture layout suggested by the refinement utility:\n\n"
        )

        unique_suggested_packages = sorted(dataframe["suggested_package_name"].unique())

        for idx, package in enumerate(unique_suggested_packages, 1):
            f.write(f" {idx:02d}.{package}\n")

            if package in merged_packages_registry:
                bundled_domains = merged_packages_registry[package]
                f.write("   >> Contains Bundled Legacy Packages:\n")
                for legacy_package in sorted(bundled_domains):
                    f.write(f"      >> {legacy_package}\n")
        f.write("\n" + "=" * 100 + "\n\n")

        f.write("REQUIRED CLASS MOVES (Package Changes)\n")
        f.write("-" * 50 + "\n")
        f.write(
            "Execute the following class moves to achieve the optimized target architectural state:\n\n"
        )

        dataframeOrdered = dataframe.sort_values(by=["package_name", "class_name"])

        total_classes = len(dataframeOrdered)
        total_moves = 0

        for _, row in dataframeOrdered.iterrows():
            class_name = row["class_name"]
            source_package = row["package_name"]
            destination_package = row["suggested_package_name"]

            # Evaluate if the class is actually changing its domain or just remaining stable
            if source_package != destination_package:
                total_moves += 1
                transition_line = (
                    f"  [MOVE] {class_name} [{source_package}] "
                    f"--> [{destination_package}]\n"
                )
                f.write(transition_line)

        # Refactoring Summary
        f.write("\n" + "-" * 50 + "\n")
        f.write("REFACTORING SUMMARY\n")
        mobility_rate = (total_moves / total_classes) * 100 if total_classes > 0 else 0
        f.write(f"  >Total Evaluated Classes  : {total_classes}\n")
        f.write(f"  >Required Class Migrations: {total_moves}\n")
        f.write(f"  >Codebase Mobility Rate   : {mobility_rate:.2f}%\n")
        f.write("=" * 100 + "\n")

        print(f"Successfully outputed the refactoring report at {output_file_path}")
