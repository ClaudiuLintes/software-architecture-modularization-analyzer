import argparse
import json
from pathlib import Path
from utils.paths import TEST_FILES_JSON_PATH
import utils.debug_utility


def remove_threshold_type(value):
    fvalue = float(value)
    if fvalue <= 0.0 or fvalue >= 1.0:
        raise argparse.ArgumentTypeError(
            f"Threshold {value} is out of bounds. Must be inside the internal (0.0,1.0)"
        )
    return fvalue


def positive_float_type(value):
    fvalue = float(value)
    if fvalue < 0:
        raise argparse.ArgumentTypeError(
            f"{value} is not a positive float. The value must be >=0 "
        )
    return fvalue


class ArgumentBuilder:
    def __init__(self, path: Path = Path(TEST_FILES_JSON_PATH)):
        with open(path, "r") as f:
            self.data = json.load(f)

    def get_all_test_file_fullnames(self, fileType: str) -> list[str]:
        return list(self.data[fileType].values())

    def get_all_test_file_simplenames(self, fileType: str) -> list[str]:
        return list(self.data[fileType].keys())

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
            "--starting-seed",
            "-s-seed",
            type=int,
            default=1,
            help="Starting seed for clustering algorithms",
        )
        parser.add_argument(
            "--num-seeds",
            "-n-seeds",
            type=int,
            default=10,
            help="Number of seeds to run for clustering algorithms",
        )
        parser.add_argument(
            "--split-threshold",
            "-s-thresh",
            type=remove_threshold_type,
            default=0.1,
            help="Threshold for splitting data in 2 so it will be either clustered using the cluster algorithms or using the manual clustering based on the dependency scoring criteria",
        )
        parser.add_argument(
            "--debug",
            action="store_true",
            help="Enable debug mode for detailed logging",
        )
        parser.add_argument(
            "--run-extractor",
            action="store_true",
            help="Enable running the extractor for the current run",
        )

        parser.add_argument(
            "--score-dep-types",
            action="store_true",
            default=True,
            dest="doScoreDependencyTypes",
            help="Enable/Disable doScoreDependencyTypes",
        )

        parser.add_argument(
            "--store-clean",
            "-sc",
            action="store_true",
            help="Enable storing the clean dependencies data",
        )

        # === Special Running Modes ===

        specialModes = parser.add_mutually_exclusive_group(required=False)
        specialModes.add_argument(
            "--calibration-mode",
            "-cm",
            action="store_true",
            help="Enable running the program for calibration (unnecessary data isn't stored (only store modularity scores))",
        )
        specialModes.add_argument(
            "--integrity-checker-mode",
            "-icm",
            action="store_true",
            help="Enable running the program for integrity checking (data is deleted after check is done)",
        )
        specialModes.add_argument(
            "--maintanance-mode",
            "--mm",
            action="store_true",
            help="Enable running the program in maintanance mode (save all data for analyizing it using an external tool)",
        )

        # === Extra Configuration ===

        # clusterPlotting

        clusterPlots = parser.add_argument_group("Cluster Plotting")
        clusterPlots.add_argument(
            "--plot-manual",
            action="store_true",
            dest="plot_cluster_manual",
            help="Enable plotting for the manual default package structure cluster",
        )
        clusterPlots.add_argument(
            "--plot-louvain-nx",
            action="store_true",
            dest="plot_cluster_louvain_nx",
            help="Enable plotting for the NetworkX Louvain Cluster Algorithm",
        )
        clusterPlots.add_argument(
            "--plot-louvain-skn",
            action="store_true",
            dest="plot_cluster_louvain_skn",
            help="Enable plotting for the Scikit Louvain Cluster Algorithm",
        )
        clusterPlots.add_argument(
            "--plot-leiden-ig",
            action="store_true",
            dest="plot_cluster_leiden_ig",
            help="Enable plotting for the IGraph Leiden Cluster Algorithm",
        )
        clusterPlots.add_argument(
            "--plot-leiden-skn",
            action="store_true",
            dest="plot_cluster_leiden_skn",
            help="Enable plotting for the Scikit Louvain Cluster Algorithm",
        )

        # = Parameters =

        # Multipliers

        multipliers = parser.add_argument_group("Multipliers")
        multipliers.add_argument(
            "--mult-methods",
            type=positive_float_type,
            default=3.0,
            dest="multiplier_methods",
            help="uniqueMethodsScoreMultiplier",
        )
        multipliers.add_argument(
            "--mult-classes",
            type=positive_float_type,
            default=5.0,
            dest="multiplier_classes",
            help="uniqueClassesScoreMultiplier",
        )

        # Dependency Score Weights Group
        group_weights = parser.add_argument_group("Dependency Score Weights")
        group_weights.add_argument(
            "--weight-inbound",
            type=positive_float_type,
            default=1.0,
            dest="weight_inbound",
            help="Inbound weight",
        )
        group_weights.add_argument(
            "--weight-outbound",
            type=positive_float_type,
            default=0.25,
            dest="weight_outbound",
            help="Outbound weight",
        )
        group_weights.add_argument(
            "--weight-self",
            type=positive_float_type,
            default=0.25,
            dest="weight_self",
            help="Self weight",
        )

        # Dependency Type Scores Group
        group_types = parser.add_argument_group("Dependency Type Scores")
        group_types.add_argument(
            "--score-lambda",
            type=positive_float_type,
            default=2.0,
            dest="score_lambda",
            help="LAMBDA_EXPRESSION score",
        )
        group_types.add_argument(
            "--score-field",
            type=positive_float_type,
            default=2.0,
            dest="score_field",
            help="FIELD_ACCESS score",
        )
        group_types.add_argument(
            "--score-method",
            type=positive_float_type,
            default=3.0,
            dest="score_method",
            help="METHOD_CALL score",
        )
        group_types.add_argument(
            "--score-constructor",
            type=positive_float_type,
            default=5.0,
            dest="score_constructor",
            help="CONSTRUCTOR_CALL score",
        )
        group_types.add_argument(
            "--score-extends",
            type=positive_float_type,
            default=10.0,
            dest="score_extends",
            help="EXTENDS_RELATION score",
        )

        # Class Name Bonus Group
        group_bonus = parser.add_argument_group("Class Name Bonus")
        group_bonus.add_argument(
            "--bonus-inner",
            type=positive_float_type,
            default=1.5,
            dest="bonus_inner",
            help="innerClass bonus",
        )
        group_bonus.add_argument(
            "--bonus-array",
            type=positive_float_type,
            default=1.2,
            dest="bonus_array",
            help="arrayClass bonus",
        )
        group_bonus.add_argument(
            "--bonus-default",
            type=positive_float_type,
            default=1.0,
            dest="bonus_default",
            help="default class bonus",
        )

        return parser.parse_args()

    def use_plot_arguments(self, args: argparse.Namespace):
        utils.debug_utility.PLOT_FLAGS["ManualNetworkxClusters"] = (
            args.plot_cluster_manual
        )
        utils.debug_utility.PLOT_FLAGS["LouvainNetworkxClusters"] = (
            args.plot_cluster_louvain_nx
        )
        utils.debug_utility.PLOT_FLAGS["LouvainSKNetworkClusters"] = (
            args.plot_cluster_louvain_skn
        )
        utils.debug_utility.PLOT_FLAGS["LeidenIGraphClusters"] = (
            args.plot_cluster_leiden_ig
        )
        utils.debug_utility.PLOT_FLAGS["LeidenSKNetworkClusters"] = (
            args.plot_cluster_leiden_skn
        )

    def get_user_parameter_dictionary(self, args: argparse.Namespace) -> dict:

        self.use_plot_arguments(args)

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
