import pytest

from app.rules import Observation, Recipe, evaluate
from demo import scenarios


@pytest.mark.parametrize(
    "change,expected",
    [
        ("error", "ERROR"),
        ("inconclusive", "HUMAN_REVIEW"),
        ("empty", "HUMAN_REVIEW"),
        ("confidence", "HUMAN_REVIEW"),
        ("region", "REJECTED"),
        ("unknown", "REJECTED"),
        ("boundary", "APPROVED"),
    ],
)
def test_decision(change, expected):
    case = next(scenarios())
    fixture = case["fixture"]
    first = fixture["detections"][0]
    match change:
        case "empty":
            fixture["detections"] = []
        case "confidence":
            first["confidence"] = 0.89
        case "boundary":
            first["confidence"] = 0.9
        case "region":
            first["box"] = fixture["detections"][-1]["box"]
        case "unknown":
            first["label"] = "other"
        case _:
            fixture["status"] = change
    assert (
        evaluate(Recipe(**case["recipe"]), Observation(**fixture))["decision"]
        == expected
    )


def test_range():
    case = list(scenarios())[1]
    case["fixture"]["detections"].pop()
    assert (
        evaluate(Recipe(**case["recipe"]), Observation(**case["fixture"]))["decision"]
        == "APPROVED"
    )
