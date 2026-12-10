import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.neighbors import NearestNeighbors


class ItemKnnRecommender:
    """Filtrage collaboratif item-item basé sur la similarité cosinus."""

    def __init__(self, n_neighbors: int = 20, min_item_ratings: int = 5):
        self.n_neighbors = n_neighbors
        self.min_item_ratings = min_item_ratings
        self.movie_ids: np.ndarray | None = None
        self.global_mean: float = 0.0
        self.n_ratings: int = 0
        self.n_users: int = 0
        self.n_movies: int = 0
        self._movie_index: dict[int, int] = {}
        self._neighbors: np.ndarray | None = None
        self._similarities: np.ndarray | None = None
        self._item_means: np.ndarray | None = None

    def fit(self, ratings: pd.DataFrame) -> "ItemKnnRecommender":
        counts = ratings.groupby("movie_id")["rating"].transform("size")
        ratings = ratings[counts >= self.min_item_ratings]
        if ratings["movie_id"].nunique() < 2:
            raise ValueError("Not enough movies to fit the model")

        movie_ids, item_idx = np.unique(ratings["movie_id"].to_numpy(), return_inverse=True)
        _, user_idx = np.unique(ratings["user_id"].to_numpy(), return_inverse=True)
        values = ratings["rating"].to_numpy(dtype=np.float64)
        n_users = int(user_idx.max()) + 1
        matrix = csr_matrix((values, (item_idx, user_idx)), shape=(len(movie_ids), n_users))

        n_items = len(movie_ids)
        k = min(self.n_neighbors + 1, n_items)
        knn = NearestNeighbors(n_neighbors=k, metric="cosine", algorithm="brute").fit(matrix)
        distances, indices = knn.kneighbors(matrix)

        # On retire chaque film de sa propre liste de voisins
        is_self = indices == np.arange(n_items)[:, None]
        is_self[~is_self.any(axis=1), -1] = True
        keep = ~is_self
        self._neighbors = indices[keep].reshape(n_items, k - 1)
        self._similarities = np.clip((1.0 - distances)[keep].reshape(n_items, k - 1), 0.0, 1.0)

        self._item_means = np.asarray(matrix.sum(axis=1)).ravel() / np.diff(matrix.indptr)
        self.movie_ids = movie_ids
        self._movie_index = {int(m): i for i, m in enumerate(movie_ids)}
        self.global_mean = float(values.mean())
        self.n_ratings = len(ratings)
        self.n_users = n_users
        self.n_movies = n_items
        return self

    def predict(self, user_ratings: dict[int, float], movie_id: int) -> float:
        """Note prédite : moyenne du film + écart pondéré des voisins déjà notés."""
        self._check_fitted()
        idx = self._movie_index.get(movie_id)
        if idx is None:
            return self.global_mean
        numerator = denominator = 0.0
        for neighbor_idx, sim in zip(self._neighbors[idx], self._similarities[idx]):
            rating = user_ratings.get(int(self.movie_ids[neighbor_idx]))
            if rating is not None and sim > 0:
                numerator += sim * (rating - self._item_means[neighbor_idx])
                denominator += sim
        if denominator <= 0:
            return float(self._item_means[idx])
        return float(np.clip(self._item_means[idx] + numerator / denominator, 0.5, 5.0))

    def predict_baseline(self, movie_id: int) -> float:
        """Baseline : note moyenne du film (ou moyenne globale si inconnu)."""
        self._check_fitted()
        idx = self._movie_index.get(movie_id)
        return self.global_mean if idx is None else float(self._item_means[idx])

    def recommend(
        self, user_ratings: dict[int, float], n: int = 10, shrinkage: float = 1.0
    ) -> list[tuple[int, float]]:
        """Top n films non vus, avec leur note prédite."""
        self._check_fitted()
        totals: dict[int, list[float]] = {}
        for movie_id, rating in user_ratings.items():
            idx = self._movie_index.get(movie_id)
            if idx is None:
                continue
            deviation = rating - self._item_means[idx]
            for candidate_idx, sim in zip(self._neighbors[idx], self._similarities[idx]):
                if sim <= 0:
                    continue
                acc = totals.setdefault(int(candidate_idx), [0.0, 0.0])
                acc[0] += sim * deviation
                acc[1] += sim

        scored = []
        for candidate_idx, (numerator, denominator) in totals.items():
            candidate_id = int(self.movie_ids[candidate_idx])
            if candidate_id in user_ratings:
                continue
            predicted = self._item_means[candidate_idx] + numerator / (denominator + shrinkage)
            scored.append((candidate_id, float(np.clip(predicted, 0.5, 5.0))))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:n]

    def _check_fitted(self) -> None:
        if self._neighbors is None:
            raise RuntimeError("Model is not fitted")
