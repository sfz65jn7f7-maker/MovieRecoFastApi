from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import joblib

from app.ml.recommender import ItemKnnRecommender


@dataclass
class TrainedModel:
    model: ItemKnnRecommender
    metrics: dict
    trained_at: datetime


class ModelStore(ABC):
    @abstractmethod
    def save(self, trained: TrainedModel) -> None: ...

    @abstractmethod
    def load(self) -> TrainedModel | None: ...


class JoblibModelStore(ModelStore):
    def __init__(self, path: Path):
        self._path = path
        self._cache: TrainedModel | None = None

    def save(self, trained: TrainedModel) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(trained, self._path)
        self._cache = trained

    def load(self) -> TrainedModel | None:
        if self._cache is None and self._path.exists():
            self._cache = joblib.load(self._path)
        return self._cache
