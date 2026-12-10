import pandas as pd
from neo4j import Driver

from app.repositories.ratings_dataset_repository import RatingsDatasetRepository

FETCH_QUERY = """
MATCH (u:User)-[r:RATED]->(m:Movie)
RETURN u.id AS user_id, m.id AS movie_id, r.rating AS rating
"""


class Neo4jRatingsDatasetRepository(RatingsDatasetRepository):
    def __init__(self, driver: Driver, database: str):
        self._driver = driver
        self._database = database

    def fetch_all(self) -> pd.DataFrame:
        with self._driver.session(database=self._database) as session:
            rows = session.execute_read(
                lambda tx: [record.data() for record in tx.run(FETCH_QUERY)]
            )
        return pd.DataFrame(rows, columns=["user_id", "movie_id", "rating"])
