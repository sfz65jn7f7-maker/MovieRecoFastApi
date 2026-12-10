from datetime import datetime, timezone

from app.ml.evaluation import evaluate
from app.ml.model_store import ModelStore, TrainedModel
from app.ml.recommender import ItemKnnRecommender
from app.models.recommendation import ModelInfo, RecommendationOut, TrainingMetrics
from app.repositories.movie_repository import MovieRepository
from app.repositories.rating_repository import RatingRepository
from app.repositories.ratings_dataset_repository import RatingsDatasetRepository
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserNotFoundError

MIN_TRAINING_RATINGS = 100


class ModelNotTrainedError(Exception):
    pass


class NotEnoughDataError(Exception):
    pass


class RecommendationService:
    def __init__(
        self,
        dataset: RatingsDatasetRepository,
        ratings: RatingRepository,
        users: UserRepository,
        movies: MovieRepository,
        store: ModelStore,
        n_neighbors: int = 20,
        min_item_ratings: int = 5,
    ):
        self._dataset = dataset
        self._ratings = ratings
        self._users = users
        self._movies = movies
        self._store = store
        self._n_neighbors = n_neighbors
        self._min_item_ratings = min_item_ratings

    def train(self) -> ModelInfo:
        data = self._dataset.fetch_all()
        if len(data) < MIN_TRAINING_RATINGS:
            raise NotEnoughDataError(
                f"At least {MIN_TRAINING_RATINGS} ratings are required to train the model"
            )
        try:
            scores = evaluate(data, self._n_neighbors, self._min_item_ratings)
            model = ItemKnnRecommender(self._n_neighbors, self._min_item_ratings).fit(data)
        except ValueError as error:
            raise NotEnoughDataError(str(error)) from error

        metrics = TrainingMetrics(
            **scores,
            n_ratings=model.n_ratings,
            n_users=model.n_users,
            n_movies=model.n_movies,
            n_neighbors=self._n_neighbors,
        )
        trained = TrainedModel(model, metrics.model_dump(), datetime.now(timezone.utc))
        self._store.save(trained)
        return ModelInfo(trained_at=trained.trained_at, metrics=metrics)

    def get_info(self) -> ModelInfo:
        trained = self._store.load()
        if trained is None:
            raise ModelNotTrainedError()
        return ModelInfo(
            trained_at=trained.trained_at, metrics=TrainingMetrics(**trained.metrics)
        )

    def recommend(self, user_id: int, limit: int) -> list[RecommendationOut]:
        trained = self._store.load()
        if trained is None:
            raise ModelNotTrainedError()
        if self._users.get_by_id(user_id) is None:
            raise UserNotFoundError(user_id)

        history = {
            rating.movie_id: rating.rating
            for rating in self._ratings.list_by_user(user_id, 100_000, 0)
        }
        if not history:
            raise NotEnoughDataError(f"User {user_id} has not rated any movie yet")

        results = []
        for movie_id, predicted in trained.model.recommend(history, limit):
            movie = self._movies.get_by_id(movie_id)
            if movie is not None:
                results.append(
                    RecommendationOut(
                        movie_id=movie.id,
                        title=movie.title,
                        year=movie.year,
                        genres=movie.genres,
                        predicted_rating=round(predicted, 2),
                    )
                )
        return results
