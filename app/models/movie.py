from pydantic import BaseModel


class MovieOut(BaseModel):
    id: int
    title: str
    year: int | None = None
    genres: list[str] = []


class MovieDetail(MovieOut):
    avg_rating: float | None = None
    ratings_count: int = 0
