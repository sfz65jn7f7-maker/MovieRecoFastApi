from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.dependencies import get_rating_service, get_user_service
from app.models.rating import RatingOut
from app.models.user import UserOut
from app.services.rating_service import RatingService
from app.services.user_service import UserNotFoundError, UserService

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(service: UserService = Depends(get_user_service)):
    return service.create_user()


@router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: int, service: UserService = Depends(get_user_service)):
    try:
        return service.get_user(user_id)
    except UserNotFoundError:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")


@router.get("/{user_id}/ratings", response_model=list[RatingOut])
def list_user_ratings(
    user_id: int,
    limit: int = Query(20, ge=1, le=100),
    skip: int = Query(0, ge=0),
    service: RatingService = Depends(get_rating_service),
):
    try:
        return service.list_user_ratings(user_id, limit, skip)
    except UserNotFoundError:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
