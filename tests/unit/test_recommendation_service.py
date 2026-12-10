import numpy as np
import pandas as pd
import pytest

from app.ml.model_store import ModelStore, TrainedModel
from app.models.movie import MovieDetail
from app.models.rating import RatingOut
from app.models.user import UserOut
from app.repositories.movie_repository import MovieRepository
from app.repositories.rating_repository import RatingRepository
from app.repositories.ratings_dataset_repository import RatingsDatasetRepository
from app.repositories.user_repository import UserRepository
from app.services.recommendation_service import (
    ModelNotTrainedError,
    NotEnoughDataError,
    RecommendationService,
)
from app.services.user_service import UserNotFoundError


def make_dataset() -> pd.DataFrame:
    rng = np.random.default_rng(0)
    rows = []
    for user_id in range(1, 41):
        for movie_id in rng.choice(np.arange(1, 11), size=6, replace=False):
            rows.append((user_id, int(movie_id), float(rng.choice([3.0, 3.5, 4.0, 4.5, 5.0]))))
    return pd.DataFrame(rows, columns=["user_id", "movie_id", "rating"])


class FakeDatasetRepository(RatingsDatasetRepository):
    def __init__(self, data):
        self._data = data

    def fetch_all(self):
        return self._data


class FakeRatingRepository(RatingRepository):
    def __init__(self, data):
        self._data = data

    def upsert(self, user_id, movie_id, rating):
        raise NotImplementedError

    def list_by_user(self, user_id, limit, skip):
        rows = self._data[self._data["user_id"] == user_id]
        return [
            RatingOut(user_id=user_id, movie_id=int(r.movie_id), title="x", rating=float(r.rating))
            for r in rows.itertuples()
        ]


class FakeUserRepository(UserRepository):
    def __init__(self, known_ids):
        self._known = known_ids

    def create(self):
        raise NotImplementedError

    def get_by_id(self, user_id):
        return UserOut(id=user_id) if user_id in self._known else None


class FakeMovieRepository(MovieRepository):
    def list_movies(self, title, genre, limit, skip):
        return []

    def get_by_id(self, movie_id):
        return MovieDetail(id=movie_id, title=f"Movie {movie_id}", year=2000, genres=["Drama"])


class InMemoryModelStore(ModelStore):
    def __init__(self):
        self._trained = None

    def save(self, trained: TrainedModel):
        self._trained = trained

    def load(self):
        return self._trained


def build_service(data=None):
    data = make_dataset() if data is None else data
    return RecommendationService(
        FakeDatasetRepository(data),
        FakeRatingRepository(data),
        FakeUserRepository({1, 999}),
        FakeMovieRepository(),
        InMemoryModelStore(),
        n_neighbors=20,
        min_item_ratings=1,
    )


def test_recommend_requires_trained_model():
    with pytest.raises(ModelNotTrainedError):
        build_service().recommend(1, 5)


def test_train_reports_metrics():
    info = build_service().train()
    assert info.metrics.n_ratings == 240
    assert info.metrics.rmse_knn > 0
    assert info.metrics.rmse_baseline > 0


def test_recommendations_exclude_already_rated_movies():
    service = build_service()
    service.train()
    rated = {r.movie_id for r in service._ratings.list_by_user(1, 100, 0)}
    recommendations = service.recommend(1, 5)
    assert 1 <= len(recommendations) <= 5
    assert rated.isdisjoint({r.movie_id for r in recommendations})


def test_unknown_user():
    service = build_service()
    service.train()
    with pytest.raises(UserNotFoundError):
        service.recommend(12345, 5)


def test_user_without_ratings():
    service = build_service()
    service.train()
    with pytest.raises(NotEnoughDataError):
        service.recommend(999, 5)


def test_train_with_too_few_ratings():
    tiny = pd.DataFrame([(1, 1, 4.0)] * 10, columns=["user_id", "movie_id", "rating"])
    with pytest.raises(NotEnoughDataError):
        build_service(tiny).train()
