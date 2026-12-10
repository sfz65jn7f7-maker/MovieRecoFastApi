from functools import lru_cache
from pathlib import Path

from fastapi import Depends
from neo4j import Driver

from app.core.config import settings
from app.core.database import get_driver
from app.ml.model_store import JoblibModelStore, ModelStore
from app.repositories.movie_repository import MovieRepository
from app.repositories.neo4j_movie_repository import Neo4jMovieRepository
from app.repositories.neo4j_rating_repository import Neo4jRatingRepository
from app.repositories.neo4j_ratings_dataset_repository import (
    Neo4jRatingsDatasetRepository,
)
from app.repositories.neo4j_user_repository import Neo4jUserRepository
from app.repositories.rating_repository import RatingRepository
from app.repositories.ratings_dataset_repository import RatingsDatasetRepository
from app.repositories.user_repository import UserRepository
from app.services.movie_service import MovieService
from app.services.rating_service import RatingService
from app.services.recommendation_service import RecommendationService
from app.services.user_service import UserService


def get_movie_repository(driver: Driver = Depends(get_driver)) -> MovieRepository:
    return Neo4jMovieRepository(driver, settings.neo4j_database)


def get_user_repository(driver: Driver = Depends(get_driver)) -> UserRepository:
    return Neo4jUserRepository(driver, settings.neo4j_database)


def get_rating_repository(driver: Driver = Depends(get_driver)) -> RatingRepository:
    return Neo4jRatingRepository(driver, settings.neo4j_database)


def get_ratings_dataset_repository(
    driver: Driver = Depends(get_driver),
) -> RatingsDatasetRepository:
    return Neo4jRatingsDatasetRepository(driver, settings.neo4j_database)


@lru_cache
def get_model_store() -> ModelStore:
    return JoblibModelStore(Path(settings.model_path))


def get_movie_service(
    repository: MovieRepository = Depends(get_movie_repository),
) -> MovieService:
    return MovieService(repository)


def get_user_service(
    repository: UserRepository = Depends(get_user_repository),
) -> UserService:
    return UserService(repository)


def get_rating_service(
    ratings: RatingRepository = Depends(get_rating_repository),
    users: UserRepository = Depends(get_user_repository),
    movies: MovieRepository = Depends(get_movie_repository),
) -> RatingService:
    return RatingService(ratings, users, movies)


def get_recommendation_service(
    dataset: RatingsDatasetRepository = Depends(get_ratings_dataset_repository),
    ratings: RatingRepository = Depends(get_rating_repository),
    users: UserRepository = Depends(get_user_repository),
    movies: MovieRepository = Depends(get_movie_repository),
    store: ModelStore = Depends(get_model_store),
) -> RecommendationService:
    return RecommendationService(
        dataset,
        ratings,
        users,
        movies,
        store,
        settings.ml_n_neighbors,
        settings.ml_min_item_ratings,
    )
