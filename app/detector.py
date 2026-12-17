from typing import Protocol

from .rules import Observation


class Detector(Protocol):
    model: str
    version: str

    def detect(self) -> Observation: ...


class SimulatedDetector:
    model = "simulated"
    version = "1"

    def __init__(self, fixture: Observation):
        self.fixture = fixture

    def detect(self) -> Observation:
        return self.fixture
