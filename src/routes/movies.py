import math
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import MovieModel
from src.database.session import get_db

from src.schemas.movies import MovieListResponseSchema, MovieDetailResponseSchema

router = APIRouter()

DBDep = Annotated[AsyncSession, Depends(get_db)]

@router.get("/movies/", response_model=MovieListResponseSchema)
async def get_movies(
    db: DBDep,
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=10, ge=1, le=20)
):
    movies = await db.scalars(select(MovieModel).offset((page - 1) * per_page).limit(per_page))
    movies = movies.all()

    if len(movies) == 0:
        raise HTTPException(
            status_code=404, detail="No movies found."
        )

    count_movies = await db.scalar(select(func.count()).select_from(MovieModel))

    prev_page = f"/theater/movies/?page={page - 1}&per_page={per_page}"
    if page == 1:
        prev_page = None

    next_page = f"/theater/movies/?page={page + 1}&per_page={per_page}"
    if page == math.ceil(count_movies/per_page):
        next_page = None

    result = {
        "movies": movies,
        "prev_page": prev_page,
        "next_page": next_page,
        "total_pages": math.ceil(count_movies/per_page),
        "total_items": count_movies,
    }

    return result


@router.get("/movies/{movie_id}/", response_model=MovieDetailResponseSchema)
async def get_movie(db: DBDep, movie_id: int):
    result = await db.execute(select(MovieModel).where(MovieModel.id == movie_id))
    movie = result.scalar_one_or_none()

    if not movie:
        raise HTTPException(
            status_code=404,
            detail="Movie with the given ID was not found."
        )

    return movie

