from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db, MovieModel
from schemas.movies import (
    MovieDetailResponseSchema,
    MovieListResponseSchema,
)

router = APIRouter()


def build_page_link(page: int, per_page: int) -> str:
    return f"/theater/movies/?page={page}&per_page={per_page}"


@router.get("/movies/", response_model=MovieListResponseSchema)
async def get_movies(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
) -> MovieListResponseSchema:
    total_items = await db.scalar(
        select(func.count()).select_from(MovieModel)
    )
    if not total_items:
        raise HTTPException(status_code=404, detail="No movies found.")

    total_pages = (total_items + per_page - 1) // per_page
    if page > total_pages:
        raise HTTPException(status_code=404, detail="No movies found.")

    result = await db.execute(
        select(MovieModel)
        .order_by(MovieModel.id)
        .offset((page - 1) * per_page)
        .limit(per_page)
    )
    movies = result.scalars().all()

    return MovieListResponseSchema(
        movies=[
            MovieDetailResponseSchema.model_validate(movie)
            for movie in movies
        ],
        prev_page=build_page_link(page - 1, per_page) if page > 1 else None,
        next_page=(
            build_page_link(page + 1, per_page)
            if page < total_pages
            else None
        ),
        total_pages=total_pages,
        total_items=total_items,
    )


@router.get(
    "/movies/{movie_id}/", response_model=MovieDetailResponseSchema
)
async def get_movie(
    movie_id: int, db: AsyncSession = Depends(get_db)
) -> MovieModel:
    movie = await db.get(MovieModel, movie_id)
    if movie is None:
        raise HTTPException(
            status_code=404,
            detail="Movie with the given ID was not found.",
        )
    return movie
