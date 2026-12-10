from pydantic import BaseModel, Field, field_validator


class RatingCreate(BaseModel):
    user_id: int
    movie_id: int
    rating: float = Field(ge=0.5, le=5.0)

    @field_validator("rating")
    @classmethod
    def must_be_half_step(cls, value: float) -> float:
        if (value * 2) % 1 != 0:
            raise ValueError("rating must be a multiple of 0.5")
        return value


class RatingOut(BaseModel):
    user_id: int
    movie_id: int
    title: str
    rating: float
