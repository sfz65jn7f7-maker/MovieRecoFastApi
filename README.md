# Movie Reco API

REST API that recommends movies, built with **FastAPI**, **Neo4j** and **scikit-learn**.
Ratings live in a graph database; an item-based k-NN model (cosine similarity) turns them into personalised recommendations.

## Features

- Browse and filter movies by title or genre
- Create users and rate movies (a rating is updated, never duplicated)
- Train a collaborative-filtering model and inspect its metrics
- Get top-N recommendations for any user
- Interactive documentation with Swagger UI

## Tech stack

Python · FastAPI · Neo4j (Desktop 2) · scikit-learn · pandas · pytest

Neo4j is the only database. The trained model is stored as a file (`models/*.joblib`), not in a database.

## Graph model

```
(:User {id}) -[:RATED {rating, timestamp}]-> (:Movie {id, title, year}) -[:HAS_GENRE]-> (:Genre {name})
```

Dataset: [MovieLens latest-small](https://grouplens.org/datasets/movielens/latest/) (about 100k ratings, 9.7k movies, 610 users).

## Architecture

MVC with a repository layer. Each layer depends on abstractions, never on Neo4j directly.

```
controllers/   FastAPI routers (HTTP only)
services/      business rules and orchestration
repositories/  abstract interfaces + Neo4j implementations
models/        Pydantic schemas
ml/            recommender, evaluation, model storage
core/          configuration, Neo4j driver, dependency injection
```

SOLID in practice:

- **S**: one responsibility per class (controller = HTTP, service = rules, repository = Cypher)
- **O**: new storage or model implementations plug in without changing services
- **L / I**: small interfaces (e.g. `RatingsDatasetRepository` is separate from `RatingRepository`), so test fakes stay minimal
- **D**: services receive abstractions through FastAPI `Depends`

## Endpoints

| Method | Route | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/movies` | List movies (`title`, `genre`, `limit`, `skip`) |
| GET | `/movies/{id}` | Movie details with average rating |
| POST | `/users` | Create a user |
| GET | `/users/{id}` | User and number of ratings |
| GET | `/users/{id}/ratings` | User's ratings |
| POST | `/ratings` | Rate a movie (0.5 to 5.0, steps of 0.5) |
| POST | `/ml/train` | Train and evaluate the model |
| GET | `/ml/metrics` | Metrics of the current model |
| GET | `/users/{id}/recommendations` | Top-N recommendations |

## Machine learning

Item-based collaborative filtering: two movies are similar when the same users rate them similarly (cosine similarity, `NearestNeighbors`). A prediction starts from the movie's mean rating and adds the weighted deviation of the user's ratings on its neighbours.

Evaluation on a random 80/20 split of the ratings:

| Model | RMSE |
|---|---|
| Baseline (movie mean rating) | 0.9868 |
| Item-based k-NN (k = 20) | **0.9453** |

Trained on 90,275 ratings, 611 users and 3,650 movies (movies with fewer than 5 ratings are ignored).

Limitations: new users with very few ratings mostly get popular movies (cold start), and the random split does not simulate recommending future ratings.

## Getting started

Requirements: Python 3.12+ and a running Neo4j instance (Neo4j Desktop works).

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # then set your Neo4j password
```

Download `ml-latest-small.zip` from the MovieLens page, extract it into `data/` (so that `data/ml-latest-small/movies.csv` exists), then:

```powershell
python -m scripts.import_movielens
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs for Swagger UI, then call `POST /ml/train` before asking for recommendations.

## Tests

```powershell
pytest tests/unit -v          # no database needed
pytest -m integration -v      # needs a running Neo4j instance with the data imported
```

Unit tests use in-memory fakes of the repositories. Integration tests call the real API against Neo4j and clean up the users they create.
