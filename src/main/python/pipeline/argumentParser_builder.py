import argparse
import json
from pathlib import Path
from utils.paths import TEST_FILES_JSON_PATH


class ArgumentBuilder:
    def __init__(self, path: Path = Path(TEST_FILES_JSON_PATH)):
        with open(path, "r") as f:
            self.data = json.load(f)

    def get_all_test_file_fullnames(self, fileType: str) -> list[str]:
        return list(self.data[fileType].values())

    def get_file_with_version(self, fileName: str, fileType: str):
        if fileType not in self.data:
            raise ValueError("File type doesn't exist in the test file json")
        result = self.data[fileType][fileName]
        if result is None:
            raise ValueError("File name doesn't exist in the test file json")
        return result

    def get_arguments(self):
        parser = argparse.ArgumentParser(description="Run the pipeline")

        # Main Parameters

        parser.add_argument(
            "--file",
            "-f",
            type=str,
            required=True,
            dest="filePath",
            help="Name of the file to process",
        )
        parser.add_argument(
            "--starting_seed",
            "-s_seed",
            type=int,
            default=1,
            help="Starting seed for clustering algorithms",
        )
        parser.add_argument(
            "--num_seeds",
            "-n_seeds",
            type=int,
            default=10,
            help="Number of seeds to run for clustering algorithms",
        )
        parser.add_argument(
            "--split_threshold",
            "-s_thresh",
            type=float,
            default=0.1,
            help="Threshold for splitting data in 2 so it will be either clustered using the cluster algorithms or using the manual clustering based on the dependency scoring criteria",
        )
        parser.add_argument(
            "--debug",
            action="store_true",
            help="Enable debug mode for detailed logging",
        )

        # Extra Configuration

        # Multipliers

        multipliers = parser.add_argument_group("Multipliers")
        multipliers.add_argument(
            "--mult-methods",
            type=float,
            default=3.0,
            dest="multiplier_methods",
            help="uniqueMethodsScoreMultiplier",
        )
        multipliers.add_argument(
            "--mult-classes",
            type=float,
            default=5.0,
            dest="multiplier_classes",
            help="uniqueClassesScoreMultiplier",
        )

        # Dependency Score Weights Group
        group_weights = parser.add_argument_group("Dependency Score Weights")
        group_weights.add_argument(
            "--weight-inbound",
            type=float,
            default=1.0,
            dest="weight_inbound",
            help="Inbound weight",
        )
        group_weights.add_argument(
            "--weight-outbound",
            type=float,
            default=0.25,
            dest="weight_outbound",
            help="Outbound weight",
        )
        group_weights.add_argument(
            "--weight-self",
            type=float,
            default=0.25,
            dest="weight_self",
            help="Self weight",
        )

        # Dependency Type Scores Group
        group_types = parser.add_argument_group("Dependency Type Scores")
        group_types.add_argument(
            "--score-lambda",
            type=float,
            default=2.0,
            dest="score_lambda",
            help="LAMBDA_EXPRESSION score",
        )
        group_types.add_argument(
            "--score-field",
            type=float,
            default=2.0,
            dest="score_field",
            help="FIELD_ACCESS score",
        )
        group_types.add_argument(
            "--score-method",
            type=float,
            default=3.0,
            dest="score_method",
            help="METHOD_CALL score",
        )
        group_types.add_argument(
            "--score-constructor",
            type=float,
            default=5.0,
            dest="score_constructor",
            help="CONSTRUCTOR_CALL score",
        )
        group_types.add_argument(
            "--score-extends",
            type=float,
            default=10.0,
            dest="score_extends",
            help="EXTENDS_RELATION score",
        )

        # Class Name Bonus Group
        group_bonus = parser.add_argument_group("Class Name Bonus")
        group_bonus.add_argument(
            "--bonus-inner",
            type=float,
            default=1.5,
            dest="bonus_inner",
            help="innerClass bonus",
        )
        group_bonus.add_argument(
            "--bonus-array",
            type=float,
            default=1.2,
            dest="bonus_array",
            help="arrayClass bonus",
        )
        group_bonus.add_argument(
            "--bonus-default",
            type=float,
            default=1.0,
            dest="bonus_default",
            help="default class bonus",
        )

        # Root Level Variables
        parser.add_argument(
            "--score-dep-types",
            action="store_true",
            default=True,
            dest="doScoreDependencyTypes",
            help="Enable/Disable doScoreDependencyTypes",
        )

        return parser.parse_args()

    def get_user_parameter_dictionary(self, args: argparse.Namespace) -> dict:
        user_parameter_dict = {
            "multipliers": {
                "uniqueMethodsScoreMultiplier": args.multiplier_methods,
                "uniqueClassesScoreMultiplier": args.multiplier_classes,
            },
            "dependencyScoreWeights": {
                "Inbound": args.weight_inbound,
                "Outbound": args.weight_outbound,
                "Self": args.weight_self,
            },
            "dependencyTypeScores": {
                "LAMBDA_EXPRESSION": args.score_lambda,
                "FIELD_ACCESS": args.score_field,
                "METHOD_CALL": args.score_method,
                "CONSTRUCTOR_CALL": args.score_constructor,
                "EXTENDS_RELATION": args.score_extends,
            },
            "doScoreDependencyTypes": args.doScoreDependencyTypes,
            "classNameBonus": {
                "innerClass": args.bonus_inner,
                "arrayClass": args.bonus_array,
                "default": args.bonus_default,
            },
            "removedValuesThreshold": args.split_threshold,
        }
        return user_parameter_dict
