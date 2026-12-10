import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import get_driver
from app.main import app

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def new_user(client):
    response = client.post("/users")
    assert response.status_code == 201
    user_id = response.json()["id"]
    yield user_id
    with get_driver().session(database=settings.neo4j_database) as session:
        session.run("MATCH (u:User {id: $id}) DETACH DELETE u", id=user_id).consume()


def test_create_user_has_no_ratings(client, new_user):
    response = client.get(f"/users/{new_user}")
    assert response.status_code == 200
    assert response.json() == {"id": new_user, "ratings_count": 0}


def test_rate_a_movie(client, new_user):
    response = client.post(
        "/ratings", json={"user_id": new_user, "movie_id": 1, "rating": 4.5}
    )
    assert response.status_code == 201
    assert response.json()["title"] == "Toy Story"
    assert response.json()["rating"] == 4.5


def test_rating_twice_updates_instead_of_duplicating(client, new_user):
    client.post("/ratings", json={"user_id": new_user, "movie_id": 1, "rating": 2.0})
    client.post("/ratings", json={"user_id": new_user, "movie_id": 1, "rating": 5.0})
    ratings = client.get(f"/users/{new_user}/ratings").json()
    assert len(ratings) == 1
    assert ratings[0]["rating"] == 5.0


def test_invalid_rating_is_rejected(client, new_user):
    response = client.post(
        "/ratings", json={"user_id": new_user, "movie_id": 1, "rating": 3.7}
    )
    assert response.status_code == 422


def test_unknown_movie_returns_404(client, new_user):
    response = client.post(
        "/ratings", json={"user_id": new_user, "movie_id": 99999999, "rating": 4.0}
    )
    assert response.status_code == 404


def test_unknown_user_returns_404(client):
    assert client.get("/users/99999999").status_code == 404
