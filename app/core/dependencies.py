from fastapi import Depends
from neo4j import Driver

from app.core.config import settings
from app.core.database import get_driver
from app.repositories.movie_repository import MovieRepository
from app.repositories.neo4j_movie_repository import Neo4jMovieRepository
from app.services.movie_service import MovieService


def get_movie_repository(driver: Driver = Depends(get_driver)) -> MovieRepository:
    return Neo4jMovieRepository(driver, settings.neo4j_database)


def get_movie_service(
    repository: MovieRepository = Depends(get_movie_repository),
) -> MovieService:
    return MovieService(repository)
