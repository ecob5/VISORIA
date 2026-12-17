from collections import Counter
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)
]
Ratio = Annotated[float, Field(ge=0, le=1)]
Count = Annotated[int, Field(ge=0)]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Box(Model):
    left: Ratio
    top: Ratio
    right: Ratio
    bottom: Ratio

    @model_validator(mode="after")
    def validate_area(self):
        if self.left >= self.right or self.top >= self.bottom:
            raise ValueError("Empty box")
        return self


class Detection(Model):
    label: Name
    confidence: Ratio
    box: Box


class Limit(Model):
    minimum: Count
    maximum: Count

    @model_validator(mode="after")
    def validate_range(self):
        if self.minimum > self.maximum:
            raise ValueError("Reversed range")
        return self


class Recipe(Model):
    name: Name
    total: Limit
    classes: dict[Name, Limit] = Field(min_length=1)
    min_confidence: Ratio = Field(gt=0)
    regions: dict[Name, Box] = Field(default_factory=dict)

    @model_validator(mode="before")
    @classmethod
    def validate_keys(cls, data):
        if isinstance(data, dict):
            for key in ("classes", "regions"):
                mapping = data.get(key)
                if isinstance(mapping, dict) and any(k != k.strip() for k in mapping):
                    raise ValueError("Use trimmed labels")
        return data

    @model_validator(mode="after")
    def feasible(self):
        lower = sum(c.minimum for c in self.classes.values())
        upper = sum(c.maximum for c in self.classes.values())
        if max(1, lower, self.total.minimum) > min(upper, self.total.maximum):
            raise ValueError("Impossible total")
        if self.regions.keys() - self.classes.keys():
            raise ValueError("Unknown region class")
        return self


class Observation(Model):
    status: Literal["ok", "inconclusive", "error"]
    detections: list[Detection]


def evaluate(recipe: Recipe, observation: Observation):
    items = observation.detections
    checks = []

    def result(decision, reason):
        return {
            "decision": decision,
            "reason": reason,
            "checks": checks,
            "divergences": [c for c in checks if not c["passed"]],
        }

    if observation.status == "error":
        return result("ERROR", "Detector failure")
    if (
        observation.status != "ok"
        or not items
        or any(d.confidence < recipe.min_confidence for d in items)
    ):
        return result(
            "HUMAN_REVIEW", "Inconclusive, empty or low-confidence observation"
        )

    def count(label, limit, actual):
        checks.append(
            {
                "rule": "count",
                "label": label,
                "expected": limit.model_dump(),
                "actual": actual,
                "passed": limit.minimum <= actual <= limit.maximum,
            }
        )

    count(None, recipe.total, len(items))
    counts = Counter(d.label for d in items)
    for label, limit in recipe.classes.items():
        count(label, limit, counts[label])
    for label in sorted(counts.keys() - recipe.classes.keys()):
        count(label, Limit(minimum=0, maximum=0), counts[label])
    for i, item in enumerate(items):
        region = recipe.regions.get(item.label)
        if region:
            b = item.box
            x, y = (b.left + b.right) / 2, (b.top + b.bottom) / 2
            checks.append(
                {
                    "rule": "center",
                    "index": i,
                    "expected": region.model_dump(),
                    "actual": [x, y],
                    "passed": region.left <= x <= region.right
                    and region.top <= y <= region.bottom,
                }
            )
    if any(not c["passed"] for c in checks):
        return result("REJECTED", "Rule violation")
    return result("APPROVED", "All configured checks passed")
