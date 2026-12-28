from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI

from database import init_db, close_db
from routes import movie_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    await init_db()
    yield
    await close_db()


app = FastAPI(
    title="Movies homework",
    description="Description of project",
    lifespan=lifespan
)

app.include_router(movie_router)
