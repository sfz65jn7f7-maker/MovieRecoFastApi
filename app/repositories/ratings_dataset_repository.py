from abc import ABC, abstractmethod

import pandas as pd


class RatingsDatasetRepository(ABC):
    @abstractmethod
    def fetch_all(self) -> pd.DataFrame:
        """Colonnes : user_id, movie_id, rating."""
