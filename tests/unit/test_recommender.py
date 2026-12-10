import pandas as pd
import pytest

from app.ml.evaluation import evaluate
from app.ml.recommender import ItemKnnRecommender


@pytest.fixture
def ratings():
    rows = []
    for user_id, (r1, r2) in enumerate([(5, 5), (5, 5), (4, 4), (4, 4)], start=1):
        rows += [(user_id, 1, r1), (user_id, 2, r2)]
    for user_id, (r3, r4) in enumerate([(5, 5), (4, 4), (5, 5), (4, 4)], start=5):
        rows += [(user_id, 3, r3), (user_id, 4, r4)]
    return pd.DataFrame(rows, columns=["user_id", "movie_id", "rating"])


@pytest.fixture
def model(ratings):
    return ItemKnnRecommender(n_neighbors=3, min_item_ratings=1).fit(ratings)


def test_recommends_only_similar_unseen_movies(model):
    result = model.recommend({1: 5.0}, n=5)
    assert [movie_id for movie_id, _ in result] == [2]


def test_predict_uses_rated_neighbors(model):
    assert model.predict({1: 5.0}, 2) == pytest.approx(5.0)


def test_unknown_movie_falls_back_to_global_mean(model):
    assert model.predict({1: 5.0}, 999) == pytest.approx(model.global_mean)


def test_rare_movies_are_filtered_out(ratings):
    extra = pd.DataFrame([(1, 9, 3.0)], columns=["user_id", "movie_id", "rating"])
    fitted = ItemKnnRecommender(n_neighbors=3, min_item_ratings=2).fit(
        pd.concat([ratings, extra])
    )
    assert 9 not in fitted.movie_ids


def test_unfitted_model_raises():
    with pytest.raises(RuntimeError):
        ItemKnnRecommender().recommend({1: 5.0})


def test_evaluate_returns_both_rmse(ratings):
    scores = evaluate(ratings, n_neighbors=3, min_item_ratings=1, seed=0)
    assert scores["rmse_knn"] >= 0
    assert scores["rmse_baseline"] >= 0
    assert scores["test_ratings"] == 4
