from pathlib import Path

import os

print("--- PATH DEBUGGING ---")
print("Current Working Directory (CWD):", os.getcwd())
print("----------------------")

try:
    STARTING_DIRECTORY = Path(__file__).resolve().parent
except NameError:
    STARTING_DIRECTORY = Path(".").resolve()

PROJECT_ROOT = STARTING_DIRECTORY
while PROJECT_ROOT != PROJECT_ROOT.parent:
    if (PROJECT_ROOT / "src").exists():
        break
    PROJECT_ROOT = PROJECT_ROOT.parent
print("Project Root Directory:", PROJECT_ROOT)

DATABASE_PATH = PROJECT_ROOT / "src/main/resources/database/storage.db"
MAIN_CONFIG_PATH = PROJECT_ROOT / "src/main/resources/configs/python/mainConfig.json"
RUN_PARAMETERS_PATH = (
    PROJECT_ROOT / "src/main/resources/configs/python/runParameters.json"
)
JAVA_JAR_PATH = PROJECT_ROOT / "build/libs/ProiectLicenta-1.0-all.jar"
TEST_FILES_JSON_PATH = (
    PROJECT_ROOT / "src/main/resources/configs/python/availableTestFiles.json"
)
PYTHON_MAIN_PATH = PROJECT_ROOT / "src/main/python/Main.py"

DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
MAIN_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
RUN_PARAMETERS_PATH.parent.mkdir(parents=True, exist_ok=True)
