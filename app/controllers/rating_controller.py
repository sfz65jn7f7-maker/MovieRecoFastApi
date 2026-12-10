from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import get_rating_service
from app.models.rating import RatingCreate, RatingOut
from app.services.movie_service import MovieNotFoundError
from app.services.rating_service import RatingService
from app.services.user_service import UserNotFoundError

router = APIRouter(prefix="/ratings", tags=["Ratings"])


@router.post("", response_model=RatingOut, status_code=status.HTTP_201_CREATED)
def add_rating(data: RatingCreate, service: RatingService = Depends(get_rating_service)):
    try:
        return service.add_rating(data)
    except UserNotFoundError:
        raise HTTPException(status_code=404, detail=f"User {data.user_id} not found")
    except MovieNotFoundError:
        raise HTTPException(status_code=404, detail=f"Movie {data.movie_id} not found")
