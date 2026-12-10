from datetime import datetime

from pydantic import BaseModel


class RecommendationOut(BaseModel):
    movie_id: int
    title: str
    year: int | None = None
    genres: list[str] = []
    predicted_rating: float


class TrainingMetrics(BaseModel):
    rmse_knn: float
    rmse_baseline: float
    test_ratings: int
    n_ratings: int
    n_users: int
    n_movies: int
    n_neighbors: int


class ModelInfo(BaseModel):
    trained_at: datetime
    metrics: TrainingMetrics
