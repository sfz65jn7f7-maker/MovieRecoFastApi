from fastapi import APIRouter, Depends, HTTPException, Query

from app.core.dependencies import get_movie_service
from app.models.movie import MovieDetail, MovieOut
from app.services.movie_service import MovieNotFoundError, MovieService

router = APIRouter(prefix="/movies", tags=["Movies"])


@router.get("", response_model=list[MovieOut])
def list_movies(
    title: str | None = Query(None, description="Recherche dans le titre"),
    genre: str | None = Query(None, description="Ex : Comedy, Drama, Sci-Fi"),
    limit: int = Query(20, ge=1, le=100),
    skip: int = Query(0, ge=0),
    service: MovieService = Depends(get_movie_service),
):
    return service.list_movies(title, genre, limit, skip)


@router.get("/{movie_id}", response_model=MovieDetail)
def get_movie(movie_id: int, service: MovieService = Depends(get_movie_service)):
    try:
        return service.get_movie(movie_id)
    except MovieNotFoundError:
        raise HTTPException(status_code=404, detail=f"Movie {movie_id} not found")
