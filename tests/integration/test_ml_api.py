import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import get_driver
from app.core.dependencies import get_model_store
from app.main import app
from app.ml.model_store import JoblibModelStore

pytestmark = pytest.mark.integration


@pytest.fixture
def client(tmp_path):
    store = JoblibModelStore(tmp_path / "model.joblib")
    app.dependency_overrides[get_model_store] = lambda: store
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.pop(get_model_store, None)


@pytest.fixture
def new_user(client):
    user_id = client.post("/users").json()["id"]
    yield user_id
    with get_driver().session(database=settings.neo4j_database) as session:
        session.run("MATCH (u:User {id: $id}) DETACH DELETE u", id=user_id).consume()


def test_metrics_before_training_returns_409(client):
    assert client.get("/ml/metrics").status_code == 409


def test_train_then_recommend(client, new_user):
    train = client.post("/ml/train")
    assert train.status_code == 200
    metrics = train.json()["metrics"]
    assert metrics["rmse_knn"] > 0
    assert metrics["n_movies"] > 100
    assert client.get("/ml/metrics").status_code == 200

    rated = {1: 5.0, 2571: 4.0, 318: 5.0}
    for movie_id, rating in rated.items():
        client.post("/ratings", json={"user_id": new_user, "movie_id": movie_id, "rating": rating})

    response = client.get(f"/users/{new_user}/recommendations", params={"limit": 5})
    assert response.status_code == 200
    recommendations = response.json()
    assert 1 <= len(recommendations) <= 5
    assert {r["movie_id"] for r in recommendations}.isdisjoint(rated)
    assert all(0.5 <= r["predicted_rating"] <= 5.0 for r in recommendations)


def test_user_without_ratings_returns_422(client, new_user):
    client.post("/ml/train")
    assert client.get(f"/users/{new_user}/recommendations").status_code == 422
