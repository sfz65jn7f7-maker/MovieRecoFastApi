from neo4j import Driver

from app.models.user import UserOut
from app.repositories.user_repository import UserRepository

CREATE_QUERY = """
MATCH (u:User)
WITH coalesce(max(u.id), 0) + 1 AS new_id
CREATE (n:User {id: new_id})
RETURN n.id AS id, 0 AS ratings_count
"""

GET_QUERY = """
MATCH (u:User {id: $id})
OPTIONAL MATCH (u)-[r:RATED]->(:Movie)
RETURN u.id AS id, count(r) AS ratings_count
"""


class Neo4jUserRepository(UserRepository):
    def __init__(self, driver: Driver, database: str):
        self._driver = driver
        self._database = database

    def create(self):
        with self._driver.session(database=self._database) as session:
            record = session.execute_write(lambda tx: tx.run(CREATE_QUERY).single())
        return UserOut(**record.data())

    def get_by_id(self, user_id):
        with self._driver.session(database=self._database) as session:
            record = session.execute_read(lambda tx: tx.run(GET_QUERY, id=user_id).single())
        return UserOut(**record.data()) if record else None
