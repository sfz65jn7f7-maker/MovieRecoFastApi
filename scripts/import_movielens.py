import csv
import re
from pathlib import Path

from app.core.config import settings
from app.core.database import close_driver, get_driver

DATA_DIR = Path("data/ml-latest-small")
BATCH_SIZE = 1000
YEAR_RE = re.compile(r"\((\d{4})\)\s*$")

CONSTRAINTS = [
    "CREATE CONSTRAINT user_id IF NOT EXISTS FOR (u:User) REQUIRE u.id IS UNIQUE",
    "CREATE CONSTRAINT movie_id IF NOT EXISTS FOR (m:Movie) REQUIRE m.id IS UNIQUE",
    "CREATE CONSTRAINT genre_name IF NOT EXISTS FOR (g:Genre) REQUIRE g.name IS UNIQUE",
]

MOVIES_QUERY = """
UNWIND $rows AS row
MERGE (m:Movie {id: row.id})
SET m.title = row.title, m.year = row.year
WITH m, row
UNWIND row.genres AS genre
MERGE (g:Genre {name: genre})
MERGE (m)-[:HAS_GENRE]->(g)
"""

RATINGS_QUERY = """
UNWIND $rows AS row
MERGE (u:User {id: row.user_id})
WITH u, row
MATCH (m:Movie {id: row.movie_id})
MERGE (u)-[r:RATED]->(m)
SET r.rating = row.rating, r.timestamp = row.timestamp
"""


def read_movies():
    with open(DATA_DIR / "movies.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            match = YEAR_RE.search(row["title"])
            genres = [] if row["genres"] == "(no genres listed)" else row["genres"].split("|")
            yield {
                "id": int(row["movieId"]),
                "title": YEAR_RE.sub("", row["title"]).strip(),
                "year": int(match.group(1)) if match else None,
                "genres": genres,
            }


def read_ratings():
    with open(DATA_DIR / "ratings.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            yield {
                "user_id": int(row["userId"]),
                "movie_id": int(row["movieId"]),
                "rating": float(row["rating"]),
                "timestamp": int(row["timestamp"]),
            }


def run_in_batches(session, query, rows):
    batch = []
    total = 0
    for row in rows:
        batch.append(row)
        if len(batch) == BATCH_SIZE:
            session.execute_write(lambda tx, b=batch: tx.run(query, rows=b).consume())
            total += len(batch)
            batch = []
    if batch:
        session.execute_write(lambda tx, b=batch: tx.run(query, rows=b).consume())
        total += len(batch)
    return total


def main():
    driver = get_driver()
    with driver.session(database=settings.neo4j_database) as session:
        for constraint in CONSTRAINTS:
            session.run(constraint).consume()
        print("Contraintes créées")

        print(f"{run_in_batches(session, MOVIES_QUERY, read_movies())} films importés")
        print(f"{run_in_batches(session, RATINGS_QUERY, read_ratings())} notes importées")
    close_driver()


if __name__ == "__main__":
    main()
