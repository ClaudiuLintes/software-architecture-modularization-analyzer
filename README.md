# Software Architecture Modularization & Refactoring Analyzer

A modular, two-layer static-analysis and graph-clustering pipeline built in **Python** and **Java** to evaluate, cluster, and optimize software package architectures.

## Overview

* **Decoupled Analysis Pipeline:** Combines an extensible Python core engine with a pluggable Java static-analysis module (powered by **Dependency Finder**) to extract class-level and package-level dependency graphs from compiled codebases.
* **Community Detection & Benchmarking:** Implements and calibrates **Louvain** and **Leiden** graph clustering algorithms to recover architectural modules, evaluating cohesion and coupling via **Modularization Score** and **MoJo distance** metrics.
* **Heuristic Refactoring & Trade-off Analysis:** Applies custom optimization heuristics to improve modularization metrics and propose automated refactoring steps, empirically measuring the balance between metric optimization and human-readable package structure.

## General Requirements:
- Java: JDK-25 (Oracle OpenJDK 25 Used)
- Python: Python 3.14 Used and its functions in the os specific /requirements/OS.txt file

## Java Building Steps:
1. In the project root folder run the command ./gradlew.bat shadowJar
2. A new compile jar file of the Java Extractor will be created by default in the build/libs folder
3. Either rename the resulting jar to the default "JavaDependencyExtractor-1.0-all.jar" structure or change the JAVA_JAR_PATH in src/main/python/utils/paths.py to fit your new file

*Before buidling changes can be done inside the resources/java/configs/dependencyOutputterConfig.json to change the behaviour of the script, the default systems are recommended when running the entire framework*

## Python Building Steps:

### From the project root foolder activate or create a python virtual environment based on your operating system use the fallowing commands:
1. Windows `python -m venv .venv` for enviroment creation and either `.venv\Scripts\Activate.ps1` or `.venv\Scripts\activate.bat` for activating it
2. Linux `python3 -m venv .venv` for enviroment creation and `source .venv/bin/activate` for activating it
3. MacOS `python3 -m venv .venv`for enviroment creation and `source .venv/bin/activate` for activating it

### Install the necessary libraries from the specified requirement.txt file inside requirements folder based on the system

1. Windows `pip install -r requirements/windows.txt`
2. Linux `pip install -r requirements/macos.txt`
3. MacOS `pip install -r requirements/linux.txt`

### [Optional] - Check the available json & path script for any changes
1. Json configuration files reside in "src/main/resources/configs/python"
2. Path script resides in "src/main/python/utils/paths.py

# Launcher commands examples:
- Main Script: `python -u src/main/python/Main.py -f hibernate-core.jar`
- Integrity Checker: `python -u src/main/python/Integrity-Checker.py `
- Calibration Launcher: `python -u src/main/python/Calibration-Launcher.py -f hibernate-core.jar --num-seeds 10 -c1`
- Refinement Launcher: `python -u src/main/python/Refinement-Launcher.py -f hibernate-core.jar --num-seeds 10`
- For plotting and extra analysis the "DataAnalyzer SQL.ipynb" notebook can be used

*For extra help use either `-h` or `-help` in any on the above syntaxes to see all the available options*
