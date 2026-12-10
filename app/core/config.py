from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    neo4j_database: str = "neo4j"
    model_path: str = "models/item_knn.joblib"
    ml_n_neighbors: int = 20
    ml_min_item_ratings: int = 5

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
