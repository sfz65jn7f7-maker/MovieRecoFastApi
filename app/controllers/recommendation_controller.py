from fastapi import APIRouter, Depends, HTTPException, Query

from app.core.dependencies import get_recommendation_service
from app.models.recommendation import ModelInfo, RecommendationOut
from app.services.recommendation_service import (
    ModelNotTrainedError,
    NotEnoughDataError,
    RecommendationService,
)
from app.services.user_service import UserNotFoundError

router = APIRouter(tags=["Recommendations"])

NOT_TRAINED = "Model not trained yet. Call POST /ml/train first."


@router.post("/ml/train", response_model=ModelInfo)
def train_model(service: RecommendationService = Depends(get_recommendation_service)):
    try:
        return service.train()
    except NotEnoughDataError as error:
        raise HTTPException(status_code=422, detail=str(error))


@router.get("/ml/metrics", response_model=ModelInfo)
def model_metrics(service: RecommendationService = Depends(get_recommendation_service)):
    try:
        return service.get_info()
    except ModelNotTrainedError:
        raise HTTPException(status_code=409, detail=NOT_TRAINED)


@router.get("/users/{user_id}/recommendations", response_model=list[RecommendationOut])
def recommend_movies(
    user_id: int,
    limit: int = Query(10, ge=1, le=30),
    service: RecommendationService = Depends(get_recommendation_service),
):
    try:
        return service.recommend(user_id, limit)
    except ModelNotTrainedError:
        raise HTTPException(status_code=409, detail=NOT_TRAINED)
    except UserNotFoundError:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    except NotEnoughDataError as error:
        raise HTTPException(status_code=422, detail=str(error))
