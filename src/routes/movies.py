from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db, MovieModel
from schemas.movies import (
    MovieDetailResponseSchema,
    MovieListResponseSchema,
)

router = APIRouter()

DBSession = Annotated[AsyncSession, Depends(get_db)]


@router.get("/movies/", response_model=MovieListResponseSchema)
async def get_movies_list(
    request: Request,
    db: DBSession,
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=10, ge=1, le=20),
):
    offset = (page - 1) * per_page

    query = (
        select(MovieModel)
        .order_by(MovieModel.id)
        .offset(offset)
        .limit(per_page)
    )

    result = await db.scalars(query)
    movies = result.all()

    if not movies:
        raise HTTPException(
            status_code=404,
            detail="No movies found.",
        )

    total_items = await db.scalar(select(func.count()).select_from(MovieModel))

    total_pages = (total_items + per_page - 1) // per_page

    prev_page = None
    if page > 1:
        prev_page = f"{request.url.path}?page={page - 1}&per_page={per_page}"

    next_page = None
    if page < total_pages:
        next_page = f"{request.url.path}?page={page + 1}&per_page={per_page}"

    return {
        "movies": movies,
        "prev_page": prev_page,
        "next_page": next_page,
        "total_pages": total_pages,
        "total_items": total_items,
    }


@router.get(
    "/movies/{movie_id}/",
    response_model=MovieDetailResponseSchema,
)
async def get_movie_detail(movie_id: int, db: DBSession):
    query = select(MovieModel).where(MovieModel.id == movie_id)
    movie = await db.scalar(query)

    if movie is None:
        raise HTTPException(
            status_code=404,
            detail="Movie with the given ID was not found.",
        )

    return movie
