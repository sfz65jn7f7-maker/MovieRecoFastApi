from neo4j import Driver

from app.models.rating import RatingOut
from app.repositories.rating_repository import RatingRepository

UPSERT_QUERY = """
MATCH (u:User {id: $user_id}), (m:Movie {id: $movie_id})
MERGE (u)-[r:RATED]->(m)
SET r.rating = $rating, r.timestamp = toInteger(timestamp() / 1000)
RETURN u.id AS user_id, m.id AS movie_id, m.title AS title, r.rating AS rating
"""

LIST_QUERY = """
MATCH (u:User {id: $user_id})-[r:RATED]->(m:Movie)
RETURN u.id AS user_id, m.id AS movie_id, m.title AS title, r.rating AS rating
ORDER BY r.timestamp DESC
SKIP $skip LIMIT $limit
"""


class Neo4jRatingRepository(RatingRepository):
    def __init__(self, driver: Driver, database: str):
        self._driver = driver
        self._database = database

    def upsert(self, user_id, movie_id, rating):
        with self._driver.session(database=self._database) as session:
            record = session.execute_write(
                lambda tx: tx.run(
                    UPSERT_QUERY, user_id=user_id, movie_id=movie_id, rating=rating
                ).single()
            )
        return RatingOut(**record.data())

    def list_by_user(self, user_id, limit, skip):
        with self._driver.session(database=self._database) as session:
            records = session.execute_read(
                lambda tx: list(tx.run(LIST_QUERY, user_id=user_id, limit=limit, skip=skip))
            )
        return [RatingOut(**r.data()) for r in records]
