from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.database import close_driver, get_driver


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_driver().verify_connectivity()
    yield
    close_driver()


app = FastAPI(
    title="Movie Reco API",
    description="API de recommandation de films (FastAPI + Neo4j + scikit-learn)",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health")
def health():
    return {"status": "ok"}
