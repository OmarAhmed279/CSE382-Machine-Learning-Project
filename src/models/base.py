from dataclasses import dataclass
from enum import StrEnum
from typing import Literal, Callable, Any

from sklearn.base import BaseEstimator

class TaskType(StrEnum):
    CLASSIFICATION = "classification"
    REGRESSION = "regression"
    CLUSTERING = "clustering"

@dataclass(frozen=True)
class ModelSpecification:
    name: str
    task: TaskType
    estimator_fn: Callable[[], BaseEstimator]
    param_grid: dict[str, list[Any]]

    def build(self) -> BaseEstimator:
        return self.estimator_fn()