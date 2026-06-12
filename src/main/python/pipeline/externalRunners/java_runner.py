import subprocess

from utils.paths import JAVA_JAR_PATH, PROJECT_ROOT
from pathlib import Path


class JavaDependencyExtractorRunner:
    def __init__(
        self,
        inputFile: str,
        runID: str | int,
    ):
        self.inputFile = inputFile
        self.runID = str(runID)

    def run(self):
        self.inputFile = str(PROJECT_ROOT) + "/TestedFiles/" + self.inputFile
        filePath = Path(self.inputFile)
        if not filePath.is_file():
            raise FileNotFoundError(f"Input File not found at {self.inputFile} !")
        cmd = ["java", "-jar", JAVA_JAR_PATH, self.inputFile, self.runID]

        print(f"Running Java Data Extractor: {JAVA_JAR_PATH}")
        try:
            result = subprocess.run(cmd, check=True, text=True, capture_output=True)

            print("Java Output:\n", result.stdout)

        except subprocess.CalledProcessError as e:
            print("Error output:\n", e.stderr)
