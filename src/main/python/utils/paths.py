from pathlib import Path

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

DATABASE_PATH = PROJECT_ROOT / "OutputFiles/Database/storage.db"
MAIN_CONFIG_PATH = PROJECT_ROOT / "src/main/resources/configs/python/mainConfig.json"
RUN_PARAMETERS_PATH = (
    PROJECT_ROOT / "src/main/resources/configs/python/runParameters.json"
)
JAVA_JAR_PATH = PROJECT_ROOT / "JavaDependencyExtractor-1.0-all.jar"
TEST_FILES_JSON_PATH = (
    PROJECT_ROOT / "src/main/resources/configs/python/availableTestFiles.json"
)
PYTHON_MAIN_PATH = PROJECT_ROOT / "src/main/python/Main.py"

MOJO_MAIN_PATH = PROJECT_ROOT / "mojo.jar"

SOURCE_MOJO_PATH = PROJECT_ROOT / "source.rsf"
TARGET_MOJO_PATH = PROJECT_ROOT / "target.rsf"

PLOT_OUTPUT_PATH = PROJECT_ROOT / "OutputFiles/Plots"
REFACTORING_OUTPUT_PATH = PROJECT_ROOT / "OutputFiles/Refactoring"

DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
MAIN_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
RUN_PARAMETERS_PATH.parent.mkdir(parents=True, exist_ok=True)
PLOT_OUTPUT_PATH.mkdir(parents=True, exist_ok=True)
REFACTORING_OUTPUT_PATH.mkdir(parents=True, exist_ok=True)
