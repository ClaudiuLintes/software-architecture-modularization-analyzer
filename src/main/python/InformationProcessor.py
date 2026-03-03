import pandas as pd
from pathlib import Path


def initializeDataFrames():
    selfExtractedDependenciesFileName = "dependency-finderExtractedSelfDependencies"
    inboundExtractedDependenciesFileName = (
        "dependency-finderExtractedInboundDependencies"
    )
    outboundExtractedDependenciesFileName = (
        "dependency-finderExtractedOutboundDependencies"
    )

    commonExtractedCsvPath = Path("../../../../../OutputFiles/CSV/ExtractedData/")

    selfDependenciesDF = pd.read_csv(
        commonExtractedCsvPath / f"{selfExtractedDependenciesFileName}.csv"
    )
    inboundDependenciesDF = pd.read_csv(
        commonExtractedCsvPath / f"{inboundExtractedDependenciesFileName}.csv"
    )
    outboundDependenciesDF = pd.read_csv(
        commonExtractedCsvPath / f"{outboundExtractedDependenciesFileName}.csv"
    )

    return selfDependenciesDF, inboundDependenciesDF, outboundDependenciesDF


def groupCommonClassNames(
    selfDependenciesDF,
    inboundDependenciesDF,
    outboundDependenciesDF,
    uniqueMethodsScoreMultiplier=3,
    uniqueClassesScoreMultiplier=5,
):
    selfIdentifier = "Self"
    inboundIdentifier = "Inbound"
    outboundIdentifier = "Outbound"

    groupedSelfDependenciesDF = (
        selfDependenciesDF.groupby("CurrentClassName")
        .agg(
            totalScore=(f"{selfIdentifier}DependencyScore", "sum"),
            uniqueMethodsScore=(f"{selfIdentifier}FeatureName", "nunique"),
            uniqueClassesScore=(f"{selfIdentifier}ClassName", "nunique"),
        )
        .reset_index()
    )

    groupedSelfDependenciesDF["uniqueMethodsScore"] = (
        groupedSelfDependenciesDF["uniqueMethodsScore"] * uniqueMethodsScoreMultiplier
    )

    groupedSelfDependenciesDF["uniqueClassesScore"] = (
        groupedSelfDependenciesDF["uniqueClassesScore"] * uniqueClassesScoreMultiplier
    )

    groupedSelfDependenciesDF["finalScore"] = (
        groupedSelfDependenciesDF["totalScore"]
        + groupedSelfDependenciesDF["uniqueMethodsScore"]
        + groupedSelfDependenciesDF["uniqueClassesScore"]
    )

    groupedInboundDependenciesDF = (
        inboundDependenciesDF.groupby("CurrentClassName")
        .agg(
            totalScore=(f"{inboundIdentifier}DependencyScore", "sum"),
            uniqueMethodsScore=(f"{inboundIdentifier}FeatureName", "nunique"),
            uniqueClassesScore=(f"{inboundIdentifier}ClassName", "nunique"),
        )
        .reset_index()
    )

    groupedInboundDependenciesDF["uniqueMethodsScore"] = (
        groupedInboundDependenciesDF["uniqueMethodsScore"]
        * uniqueMethodsScoreMultiplier
    )

    groupedInboundDependenciesDF["uniqueClassesScore"] = (
        groupedInboundDependenciesDF["uniqueClassesScore"]
        * uniqueClassesScoreMultiplier
    )

    groupedInboundDependenciesDF["finalScore"] = (
        groupedInboundDependenciesDF["totalScore"]
        + groupedInboundDependenciesDF["uniqueMethodsScore"]
        + groupedInboundDependenciesDF["uniqueClassesScore"]
    )

    groupedOutboundDependenciesDF = (
        outboundDependenciesDF.groupby("CurrentClassName")
        .agg(
            totalScore=(f"{outboundIdentifier}DependencyScore", "sum"),
            uniqueMethodsScore=(f"{outboundIdentifier}FeatureName", "nunique"),
            uniqueClassesScore=(f"{outboundIdentifier}ClassName", "nunique"),
        )
        .reset_index()
    )

    groupedOutboundDependenciesDF["uniqueMethodsScore"] = (
        groupedOutboundDependenciesDF["uniqueMethodsScore"]
        * uniqueMethodsScoreMultiplier
    )

    groupedOutboundDependenciesDF["uniqueClassesScore"] = (
        groupedOutboundDependenciesDF["uniqueClassesScore"]
        * uniqueClassesScoreMultiplier
    )

    groupedOutboundDependenciesDF["finalScore"] = (
        groupedOutboundDependenciesDF["totalScore"]
        + groupedOutboundDependenciesDF["uniqueMethodsScore"]
        + groupedOutboundDependenciesDF["uniqueClassesScore"]
    )

    return (
        groupedSelfDependenciesDF,
        groupedInboundDependenciesDF,
        groupedOutboundDependenciesDF,
    )


def groupCommonDependencies(
    selfDependenciesDF,
    inboundDependenciesDF,
    outboundDependenciesDF,
    uniqueMethodsScoreMultiplier=3,
):

    selfIdentifier = "Self"
    inboundIdentifier = "Inbound"
    outboundIdentifier = "Outbound"

    groupedSelfDependenciesDF = (
        selfDependenciesDF.groupby(["CurrentClassName", f"{selfIdentifier}ClassName"])
        .agg(
            totalScore=(f"{selfIdentifier}DependencyScore", "sum"),
            uniqueMethodsScore=(f"{selfIdentifier}FeatureName", "nunique"),
        )
        .reset_index()
    )

    groupedSelfDependenciesDF["uniqueMethodsScore"] = (
        groupedSelfDependenciesDF["uniqueMethodsScore"] * uniqueMethodsScoreMultiplier
    )

    groupedSelfDependenciesDF["finalScore"] = (
        groupedSelfDependenciesDF["totalScore"]
        + groupedSelfDependenciesDF["uniqueMethodsScore"]
    )

    groupedInboundDependenciesDF = (
        inboundDependenciesDF.groupby(
            ["CurrentClassName", f"{inboundIdentifier}ClassName"]
        )
        .agg(
            totalScore=(f"{inboundIdentifier}DependencyScore", "sum"),
            uniqueMethodsScore=(f"{inboundIdentifier}FeatureName", "nunique"),
        )
        .reset_index()
    )

    groupedInboundDependenciesDF["uniqueMethodsScore"] = (
        groupedInboundDependenciesDF["uniqueMethodsScore"]
        * uniqueMethodsScoreMultiplier
    )

    groupedInboundDependenciesDF["finalScore"] = (
        groupedInboundDependenciesDF["totalScore"]
        + groupedInboundDependenciesDF["uniqueMethodsScore"]
    )

    groupedOutboundDependenciesDF = (
        outboundDependenciesDF.groupby(
            ["CurrentClassName", f"{outboundIdentifier}ClassName"]
        )
        .agg(
            totalScore=(f"{outboundIdentifier}DependencyScore", "sum"),
            uniqueMethodsScore=(f"{outboundIdentifier}FeatureName", "nunique"),
        )
        .reset_index()
    )

    groupedOutboundDependenciesDF["uniqueMethodsScore"] = (
        groupedOutboundDependenciesDF["uniqueMethodsScore"]
        * uniqueMethodsScoreMultiplier
    )

    groupedOutboundDependenciesDF["finalScore"] = (
        groupedOutboundDependenciesDF["totalScore"]
        + groupedOutboundDependenciesDF["uniqueMethodsScore"]
    )

    return (
        groupedSelfDependenciesDF,
        groupedInboundDependenciesDF,
        groupedOutboundDependenciesDF,
    )


"""================================================="""
"""================ Main Execution ================="""
"""================================================="""

"""================ Initialization ================="""

selfDependenciesDF, inboundDependenciesDF, outboundDependenciesDF = (
    initializeDataFrames()
)

"""=========== Data Preparation =========="""

(
    groupedSelfDependenciesDF,
    groupedInboundDependenciesDF,
    groupedOutboundDependenciesDF,
) = groupCommonClassNames(
    selfDependenciesDF, inboundDependenciesDF, outboundDependenciesDF
)

commonProcessedCsvPath = Path("../../../../../OutputFiles/CSV/ProcessedData/")
commonProcessedCsvPath.mkdir(parents=True, exist_ok=True)


selfProcessedDependenciesFileName = "dependency-finderProcessedSelfDependencies"
inboundProcessedDependenciesFileName = "dependency-finderProcessedInboundDependencies"
outboundProcessedDependenciesFileName = "dependency-finderProcessedOutboundDependencies"

groupedSelfDependenciesDF.to_csv(
    commonProcessedCsvPath / f"{selfProcessedDependenciesFileName}.csv", index=False
)
groupedInboundDependenciesDF.to_csv(
    commonProcessedCsvPath / f"{inboundProcessedDependenciesFileName}.csv", index=False
)
groupedOutboundDependenciesDF.to_csv(
    commonProcessedCsvPath / f"{outboundProcessedDependenciesFileName}.csv", index=False
)

"""============ Graphs Preparation ==========="""

(
    groupedSelfDependenciesDF,
    groupedInboundDependenciesDF,
    groupedOutboundDependenciesDF,
) = groupCommonDependencies(
    selfDependenciesDF, inboundDependenciesDF, outboundDependenciesDF
)

commonGraphedCsvPath = Path("../../../../../OutputFiles/CSV/GraphedData/")
commonGraphedCsvPath.mkdir(parents=True, exist_ok=True)

selfGraphedDependenciesFileName = "dependency-finderGraphedSelfDependencies"
inboundGraphedDependenciesFileName = "dependency-finderGraphedInboundDependencies"
outboundGraphedDependenciesFileName = "dependency-finderGraphedOutboundDependencies"

groupedSelfDependenciesDF.to_csv(
    commonGraphedCsvPath / f"{selfGraphedDependenciesFileName}.csv", index=False
)
groupedInboundDependenciesDF.to_csv(
    commonGraphedCsvPath / f"{inboundGraphedDependenciesFileName}.csv", index=False
)
groupedOutboundDependenciesDF.to_csv(
    commonGraphedCsvPath / f"{outboundGraphedDependenciesFileName}.csv", index=False
)
