import re


def getSimpleID(stepID: str) -> str:
    return stepID.split("-")[0]


def getSimpleIDList(stepIDs: str | list[str]) -> list[str]:
    if isinstance(stepIDs, str):
        return [stepIDs.split("-")[0]]
    return [stepID.split("-")[0] for stepID in stepIDs]


def removeSuffixFromKeys(dictionary: dict, suffix: str):
    newDictionary = {}
    for key, value in dictionary.items():
        if key.endswith(suffix):
            newKey = key[: -len(suffix)]
        else:
            newKey = key
        newDictionary[newKey] = value
    return newDictionary


def getClassNameBonus(className):
    bonusWeight = 1.0
    if "$" in className:
        bonusWeight = 1.5
    elif "[]" in className:
        bonusWeight = 1.2
    return bonusWeight


def cleanClassName(className: str):
    return re.split(r"[\$\[]", className)[0]
