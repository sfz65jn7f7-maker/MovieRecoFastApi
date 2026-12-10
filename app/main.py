from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.database import close_driver, get_driver

from app.controllers.movie_controller import router as movie_router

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

app.include_router(movie_router)

@app.get("/health")
def health():
    return {"status": "ok"}
