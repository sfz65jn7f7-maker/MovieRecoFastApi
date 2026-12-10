from neo4j import Driver

from app.models.movie import MovieDetail, MovieOut
from app.repositories.movie_repository import MovieRepository

LIST_QUERY = """
MATCH (m:Movie)
WHERE ($title IS NULL OR toLower(m.title) CONTAINS toLower($title))
  AND ($genre IS NULL OR EXISTS { (m)-[:HAS_GENRE]->(:Genre {name: $genre}) })
OPTIONAL MATCH (m)-[:HAS_GENRE]->(g:Genre)
WITH m, collect(g.name) AS genres
ORDER BY m.title
SKIP $skip LIMIT $limit
RETURN m.id AS id, m.title AS title, m.year AS year, genres
"""

DETAIL_QUERY = """
MATCH (m:Movie {id: $id})
OPTIONAL MATCH (m)-[:HAS_GENRE]->(g:Genre)
WITH m, collect(g.name) AS genres
OPTIONAL MATCH (:User)-[r:RATED]->(m)
RETURN m.id AS id, m.title AS title, m.year AS year, genres,
       avg(r.rating) AS avg_rating, count(r) AS ratings_count
"""


class Neo4jMovieRepository(MovieRepository):
    def __init__(self, driver: Driver, database: str):
        self._driver = driver
        self._database = database

    def list_movies(self, title, genre, limit, skip):
        with self._driver.session(database=self._database) as session:
            records = session.execute_read(
                lambda tx: list(
                    tx.run(LIST_QUERY, title=title, genre=genre, limit=limit, skip=skip)
                )
            )
        return [MovieOut(**r.data()) for r in records]

    def get_by_id(self, movie_id):
        with self._driver.session(database=self._database) as session:
            record = session.execute_read(
                lambda tx: tx.run(DETAIL_QUERY, id=movie_id).single()
            )
        if record is None or record["id"] is None:
            return None
        data = record.data()
        if data["avg_rating"] is not None:
            data["avg_rating"] = round(data["avg_rating"], 2)
        return MovieDetail(**data)
