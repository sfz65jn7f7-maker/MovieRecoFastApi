import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from app.ml.recommender import ItemKnnRecommender


def _rmse(errors: list[float]) -> float:
    return float(np.sqrt(np.mean(np.square(errors))))


def evaluate(
    ratings: pd.DataFrame,
    n_neighbors: int,
    min_item_ratings: int,
    test_size: float = 0.2,
    seed: int = 42,
) -> dict:
    """Entraîne sur 80 % des notes et mesure l'erreur sur les 20 % restants."""
    train, test = train_test_split(ratings, test_size=test_size, random_state=seed)
    model = ItemKnnRecommender(n_neighbors, min_item_ratings).fit(train)

    history = {
        user_id: dict(zip(group["movie_id"], group["rating"]))
        for user_id, group in train.groupby("user_id")
    }
    knn_errors, baseline_errors = [], []
    for row in test.itertuples(index=False):
        user_history = history.get(row.user_id, {})
        knn_errors.append(model.predict(user_history, row.movie_id) - row.rating)
        baseline_errors.append(model.predict_baseline(row.movie_id) - row.rating)

    return {
        "rmse_knn": round(_rmse(knn_errors), 4),
        "rmse_baseline": round(_rmse(baseline_errors), 4),
        "test_ratings": len(test),
    }
