import math
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db, MovieModel
from schemas import MovieListResponseSchema, MovieDetailResponseSchema

router = APIRouter()


@router.get("/movies/{movie_id}/", response_model=MovieDetailResponseSchema)
async def read_movie(
        movie_id: int,
        db: AsyncSession = Depends(get_db)
):
    db_movie = await db.get(MovieModel, movie_id)
    if db_movie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie with the given ID was not found."
        )
    return db_movie


def create_pagination_url(
        page: int,
        per_page: int
) -> str:
    return f"/theater/movies/?page={page}&per_page={per_page}"


@router.get("/movies/", response_model=MovieListResponseSchema)
async def read_movies(
        db: AsyncSession = Depends(get_db),
        per_page: int = Query(10, ge=1, le=20),
        page: int = Query(1, ge=1)
):
    db_count = select(func.count()).select_from(MovieModel)
    total_items = await db.scalar(db_count)
    skip = (page - 1) * per_page
    query = select(MovieModel).order_by(MovieModel.id).offset(skip).limit(per_page)
    result = await db.scalars(query)
    db_movies = result.all()

    if not db_movies:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No movies found."
        )

    total_pages = math.ceil(total_items / per_page)

    has_prev_page = page > 1
    has_next_page = page < total_pages

    return {
        "movies": db_movies,
        "prev_page": create_pagination_url(page=page - 1, per_page=per_page) if has_prev_page else None,
        "next_page": create_pagination_url(page=page + 1, per_page=per_page) if has_next_page else None,
        "total_pages": total_pages,
        "total_items": total_items
    }
